use sc_properties::{region_3d as r,region_state::RegionState,region_authoring::CoastalRegion};
use sc_map::native_8k;
use std::collections::BTreeMap;
use dbpf::Package;
pub const CAPE:u32=0xc2a9c48f;
pub const WIND:u32=0x5b9db0f3;
pub const FOREST:u32=0x1d52be3e;
pub const WATER:u32=0x0f92dc56;
pub const COAL:u32=0xd779c976;
pub const ORE:u32=0xd74af22b;
pub const OIL:u32=0x76d10ff2;
pub const SOIL:u32=0x28f896a4;
pub const GROUND:u32=0x6f9f6ab3;
pub const DEPTH:u32=0xab4a0ea0;
pub const FIELDS:[u32;7]=[WATER,FOREST,SOIL,WIND,COAL,ORE,OIL];
pub type Maps=BTreeMap<u32,Vec<i32>>;
pub fn make(t:&Package,stock:&BTreeMap<String,RegionState>,routes:&[sc_map::transport::Route])->Result<(CoastalRegion,Maps),String>{
 assert_eq!(r::region_visible_size(t,CAPE),8192.);
 assert_eq!(sc_properties::region_map::region_water_level(t,CAPE),Some(4928));
 let full=r::assembled_height(t,CAPE).ok_or("Missing Cape heights")?;
 let (water,forest,soil)=r::assembled_ed(t,CAPE).ok_or("Missing ecology tiles")?;
 let mut heights=Vec::with_capacity(1024*1024);
 for y in 1536..2560{heights.extend_from_slice(&full[y*4096+1536..y*4096+2560])}
 // Match the narrow roadbed to the northwestern descent. All other terrain
 // retains the source heights, including under elevated rail crossings.
 let mut best=vec![f32::INFINITY;heights.len()];let original=heights.clone();
 for w in routes[0].vertices.windows(2){
  let [x,y,z]=w[0];let dx=w[1][0]-x;let dy=w[1][1]-y;
  let ix=((x+4096.)/8.)as i32;let iy=((y+4096.)/8.)as i32;
  for j in (iy-24).max(0)..(iy+25).min(1024){
   for i in (ix-24).max(0)..(ix+25).min(1024){
    let u=(i*8-4096)as f32-x;let v=(j*8-4096)as f32-y;
    let t=((u*dx+v*dy)/(dx*dx+dy*dy)).clamp(0.,1.);
    let d=(u-t*dx).hypot(v-t*dy);let id=(j*1024+i)as usize;
    if d>66. || d>=best[id]{continue}
    best[id]=d;
    let s=((66.-d)/46.).clamp(0.,1.);
    let goal=(z+(w[1][2]-z)*t+1024.-0.5)*32.;
    let src=original[id]as f32;
    heights[id]=(src+(goal-src)*s*s*(3.-2.*s)).round()as u16;
    assert_eq!(original[id]<4928,heights[id]<4928);
   }
  }
 }
 println!("Adjusted {} mountain highway samples",original.iter().zip(&heights).filter(|(a,b)|a!=b).count());
 let before=heights.clone();
 native_8k::release::finish_water(&mut heights,-870.)?;
 assert!(before.iter().zip(&heights).all(|(&x,&y)|x==y || (x<4928 && y<4928)));
 println!("Shallow water pixels deepened by native release check = {}",before.iter().zip(&heights).filter(|(x,y)|x!=y).count());
 let mut ground=Vec::new();let mut water_depth=Vec::new();
 let mut maps:Maps=FIELDS.into_iter().map(|k|(k,vec![0;512*512])).collect();
 for y in 0..512{for x in 0..512{
  let i=y*512+x;let q=(y+768)*2048+x+768;let h=2*x+2048*y;
  let z=([0,1,1024,1025].iter().map(|j|heights[h+j] as i32).sum::<i32>()+2)/4-1;
  ground.push(z);water_depth.push((4928-48-z).max(0));
  let scale=|v:u8|v as i32*65534/255;
  let wx=x as f32*16.-4088.;let wy=y as f32*16.-4088.;
  let speed=(1.1+(z-4928).max(0)as f32/4100.+0.34*(wx/531.).sin()+0.22*(wy/396.).cos()).round().clamp(1.,3.)as i32;
  for (k,v) in [(WATER,scale(water[q])),(FOREST,if z>4928{scale(forest[q])}else{0}),(SOIL,scale(soil[q])),(WIND,speed)]{maps.get_mut(&k).unwrap()[i]=v;}
  // Small new deposits on dry ground in the inter-city gaps only.
  for (k,a,b,rx,ry) in [(OIL,424.,-528.,308.,232.),(COAL,-488.,1120.,262.,210.),(ORE,-440.,-208.,212.,318.)]{
   let d=((wx-a)/rx).powi(2)+((wy-b)/ry).powi(2);
   if z>4928 && d<1. {maps.get_mut(&k).unwrap()[i]=(54000.*(1.-d).sqrt()) as i32;}
  }
 }}
 let (uids,centers,envs)=r::plot_table(t,CAPE).unwrap();
 assert_eq!(uids.len(),3);
 for ((uid,(cx,cy)),env) in uids.iter().zip(centers).zip(envs){
  let s=&stock[uid];assert_eq!(s.environment,env);
  let (x0,y0)=(((cx+3072.)/16.)as usize,((cy+3072.)/16.)as usize);
  assert!(x0+128<=512 && y0+128<=512);
  let mut err=0i64;
  for f in &s.maps{
   assert_eq!(f.size,128);
   for j in 0..128{
    let off=(y0+j)*512+x0;
    let row=&f.values[j*128..(j+1)*128];
    if f.id==GROUND{for (k,v) in row.iter().enumerate(){if *v>4928{err+=(ground[off+k]-v).abs() as i64;}}}
    if let Some(dest)=maps.get_mut(&f.id){dest[off..off+128].copy_from_slice(row);}
   }
  }
  println!("Site {uid} ({cx},{cy}) mean terrain delta over grid = {:.3} m",err as f64/16384./32.);
  assert!(err<16384*32,"terrain / resource origin mismatch");
 }
 for i in 0..512*512{if water_depth[i]>0 {maps.get_mut(&FOREST).unwrap()[i]=0;}}
 for (&k,v) in &maps{println!("Field {k:08x} populated in {}/262144 cells. Min {} max {}",v.iter().filter(|x|**x!=0).count(),v.iter().min().unwrap(),v.iter().max().unwrap());}
 // The bootstrap assembler uses this temporary route before the authored paths replace it.
 let highway=sc_properties::region_authoring::generate_coastal_region(Default::default()).highway;
 Ok((CoastalRegion{heights,ground,water_depth,highway},maps))
}
