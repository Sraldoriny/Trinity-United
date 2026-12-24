mod roads;
mod atlas;
mod fields;
use std::{io::Read,collections::BTreeMap,fs};
use dbpf::Package;
use sc_properties::{region_authoring::*,region_bootstrap,region_state::{self,RegionState,highway_traffic::{CONNECTION,STARTER}}};
use sc_map::{native_8k as native, half_coast as hc,interchange,authored_environment as env,authored_artwork as art,identity,transport};
use fields::*;
const TEMPLATE:&str="OpenSCPTrinityUnited";
const ID:&str="1783546281";

fn stock_states(ep:&Package,g:u32)->Result<BTreeMap<String,RegionState>,String>{
 let b=region_bootstrap::catalog(ep)?.into_iter().find(|b|b.region==g).ok_or("Missing template")?;
 let mut out=BTreeMap::new();
 for (uid,k) in b.sites{
  let data=ep.read(ep.entry(dbpf::ResourceId{type_id:k.type_id,group:k.group,instance:k.instance}).unwrap()).map_err(|e|e.to_string())?;
  let mut raw=vec![];flate2::read::GzDecoder::new(&data[..]).read_to_end(&mut raw).unwrap();
  let s=region_state::read_state(&raw)?;
  if uid!="0"{assert_eq!(region_state::wind::read_wind_direction(&raw)?,Some(90));}
  out.insert(uid,s);
 }Ok(out)
}
fn main()->Result<(),String>{
 fs::create_dir_all("out").map_err(|e|e.to_string())?;
 let root=std::env::var("SIMCITY_ROOT").map_err(|_|"Set SIMCITY_ROOT to the game installation folder")?;
 let open=|s:&str|Package::open(s).map_err(|e|e.to_string());
 let installed=|s:&str|open(&format!("{root}/SimCityData/{s}.package"));
 let t=installed("SimCity_RegionTerrain0")?;let ep=installed("SimCityDataEP1")?;let game=installed("SimCity_Game")?;
 let app=installed("SimCity_App")?;
 let locale=installed("Locale/en-us/Data")?;
 let scripts=open(&format!("{root}/SimCityUserData/EcoGame/SimCity-Scripts_287520926.package"))?;
 let sources=RetailSources{terrain:&t,ep1:&ep,app:&app,game:&game,locale:&locale,language:RegionLocale::EnUs};
 let states=stock_states(&ep,CAPE)?;
 let (routes,exits)=roads::make(&states["0"]);
 let (land,maps)=fields::make(&t,&states,&routes)?;
 let markers=[roads::along(&routes[0],80.),roads::along(&routes[1],80.)];
 native::validate_highway_ends(&routes,&markers)?;
 let mut starters=hc::STARTERS;
 for (_,id,p) in &mut starters{match *id{
  0xa70fd2ca=>*p=roads::along(&routes[1],64.),
  0xa30b4f58=>*p=roads::along(routes.iter().find(|r|r.entry_id==transport::RAIL_GROUND).unwrap(),64.),
  0xb9426eca=>*p=routes.iter().find(|r|r.entry_id==transport::SHIPPING_MAIN).unwrap().vertices[0],
  0x4109a3cd=>{p[0]=978.;p[1]=1458.;},_=>{}
 }}
 let mut extra=vec![];
 for (orig,slot,k) in [(0xe9708da6,0,0x22dd0345),(STARTER,13,STARTER),(CONNECTION,9,CONNECTION)]{for p in markers{extra.push((orig,slot,k,p))}}
 println!("Assembling terrain, UI and EcoGame template.");
 let base=build_region_with_resources(&sources,&land,523,Some(&maps),1024,512)?;
 let paths=transport::encode_paths_smooth(&routes)?;
 let mut b=hc::overlay_with_paths_and_units(&sources,&base,&routes,&paths,&starters,&extra,4096.,4096.)?;
 b=hc::with_labels(b,&["Trinity United".into(),"All of Cape Trinity in one city. Follow the mountain highway down to the bay, then build across the plains.".into(),"Trinity Bay".into(),"Three highway exits, coastal rail and a working waterfront. Start at the east exit on level ground.".into()])?;
 b.map=hc::bind_city_revision(&b.map,sc_map::native_scripts::city_revision(&scripts,hc::CITY_SCRIPT)?)?;
 b.map=hc::authored_region_highways_smooth(&b.map,&routes)?;
 b.map=env::sea_level(&b.map,-870.)?;
 let biome=env::Biome::Temperate;
 b.map=env::apply_biome(&b.map,biome)?;
 b.map=sc_map::authored_forest_bounds::apply(&b.map)?;
 b.map=sc_map::runtime_targets::with_surface_targets(&b.map,&app,8192)?;
 println!("Rendering region artwork and joining three exits.");
 let rpm=sc_map::native_height::RAW_PER_METER;
 let preview=sc_map::isometric::Scene{heights:&land.heights,side:1024,sea:-870.,raw_per_meter:rpm,biome,meters:8192.,resources:&maps}.render(&routes)?;
 fs::write("out/selection.png",&preview).unwrap();
 let cover=art::normalize_png(&atlas::render(&land.heights,&maps,&routes))?;
 let uploads=BTreeMap::from([(art::ISOMETRIC_SLOT.into(),preview),(art::THUMB_SLOT.into(),cover.clone()),(art::LOADING_BACKDROP_SLOT.into(),cover.clone()),(art::BROWSE_SHELL_SLOT.into(),cover)]);
 b.map=art::replace_for_biome(&b.map,&land.heights,1024,-870.,rpm,&uploads,biome)?;
 b.map=interchange::install(&b.map,&ep,&exits,&[(1026,[0.,0.],8192.)],8192.)?;
 b=identity::isolate(b,TEMPLATE,ID,&app,&game)?;
 fs::write("isolated.dbpf",&b.map).unwrap();
 let src=open("isolated.dbpf")?;
 identity::verify(&src,TEMPLATE,ID)?;
 println!("Checking isolated city scripts, terrain and shader families.");
 let output=native::process(&src,&scripts,&game,&app,native::RUNTIME,TEMPLATE)?;
 let ratings=native::ratings::ratings(&src)?;
 let land_count=land.ground.iter().filter(|v|**v>4928).count();
 let buildable=land.ground.iter().enumerate().filter(|(i,z)|**z>4928 && (0..4).all(|d|{let j=match d{0=>i.saturating_sub(1),1=>i+1,2=>i.saturating_sub(512),_=>i+512};(land.ground.get(j).unwrap_or(z)-**z).abs()<102})).count()*100/262144;
 println!("{land_count} dry cells, approximate gentle land {buildable}%");
 for row in &mut b.ui{
  let text=std::str::from_utf8(&row.data).unwrap();
  let card=identity::template_card(text,TEMPLATE)?;
  let rated=native::ratings::rated_card(&card,ratings)?.replace("percentageBuildable:\"50\"",&format!("percentageBuildable:\"{buildable}\""));
  let mut result=text.replacen(&card,&rated,1);
  if row.id.instance==0x7ccc548c{
    // Use this installation's original callback variable names.
    let orig=game.read(game.entry(row.id).unwrap()).unwrap();
    let clean=std::str::from_utf8(&orig).unwrap();
    result=identity::merge_template_card(clean,TEMPLATE,&rated)?;
    result=single_city_trade_ui_for_template(result,TEMPLATE)?;
    assert_eq!(result.matches(&format!("mRegionTypeName===\"{TEMPLATE}\"")).count(),2);
  }
  row.data=result.into_bytes();
 }
 let descriptor=native::descriptor(&output.receipt.cities)?.unwrap();
 fs::write("out/native.json",serde_json::to_string_pretty(&output.receipt).unwrap()).unwrap();
 fs::write("out/OpenSCP-map-runtime.ini",descriptor).unwrap();
 fs::write("out/map.dbpf",&output.map).unwrap();
 fs::write("out/ui.dbpf",hc::write_overlay(&b.ui)?).unwrap();
 let p=open("out/map.dbpf")?;
 identity::verify(&p,TEMPLATE,ID)?;
 let compiled=stock_states(&p,sc_properties::region_3d::fnv1_lower(ID))?;
 assert_eq!(compiled.len(),2);
 let city=&compiled["1026"];
 assert_eq!(city.maps.len(),33);
 for (id,v) in maps.iter().chain([( &GROUND,&land.ground),(&DEPTH,&land.water_depth)]){assert_eq!(city.maps.iter().find(|m|m.id==*id).unwrap().values,*v);}
 assert_eq!(city.units.iter().filter(|u|u.id==interchange::UNIT).count(),3);
 assert_eq!(city.curves.len(),routes.iter().map(|r|r.vertices.len()-1).sum::<usize>());
 fs::write("out/curves.json",serde_json::to_string(&city.curves).unwrap()).unwrap();
 fs::write("out/units.json",serde_json::to_string(&city.units).unwrap()).unwrap();
 println!("Verified {:08x}, {} curves, {} units, {} fields, {} resources. {}",city.environment,city.curves.len(),city.units.len(),city.maps.len(),p.entries().len(),output.receipt.map_sha256);
 Ok(())
}
