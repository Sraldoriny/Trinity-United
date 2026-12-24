use sc_map::{interchange::{self, Placement},transport::*};
use sc_properties::region_state::{RegionState, StateCurve};
type Pt=[f32;3];
fn dist(a:Pt,b:Pt)->f32{(a[0]-b[0]).hypot(a[1]-b[1])}
fn cubic(a:[Pt;4],t:f32)->Pt{
 let s=1.-t;
 std::array::from_fn(|i|s*s*s*a[0][i]+3.*s*s*t*a[1][i]+3.*s*t*t*a[2][i]+t*t*t*a[3][i])
}
// The retail path list is serialized in slot order. Use endpoint incidence to
// recover direction, then sample the original curves with short shared tangents.
fn trace(curves:&[StateCurve],path:usize,start:Pt)->Vec<Pt>{
 let mut todo:Vec<_>=curves.iter().filter(|c|c.path==path).map(|c|c.controls).collect();
 let mut out=vec![]; let mut prev=start;
 while !todo.is_empty(){
  let (i,reverse)=(0..todo.len()).flat_map(|i|[(i,false),(i,true)]).min_by(|&(i,r),&(j,s)|dist(todo[i][if r{3}else{0}],prev).total_cmp(&dist(todo[j][if s{3}else{0}],prev))).unwrap();
  let mut a=todo.swap_remove(i);if reverse{a.reverse();}
  assert!(dist(prev,a[0])<if out.is_empty(){200.}else{0.1},"gap in path {path} at {prev:?}");
  if out.is_empty(){out.push(a[0])}
  let n=(a.windows(2).map(|w|dist(w[0],w[1])).sum::<f32>()/48.).ceil()as usize;
  for j in 1..n{out.push(cubic(a,j as f32/n as f32))}
  out.push(a[3]);prev=a[3];
 }out
}
fn add(a:&mut Vec<Pt>,v:Vec<Pt>){assert!(dist(*a.last().unwrap(),v[0])<0.1);a.extend(v.into_iter().skip(1));}
fn local(e:&Placement,x:f32,y:f32)->Pt{let r=e.rotation;let [a,b,z]=e.position;[a+x*r[0]+y*r[3],b+x*r[1]+y*r[4],z]}
fn push(rs:&mut Vec<Route>,entry_id:u32,vertices:Vec<Pt>){rs.push(Route{entry_id,vertices});}
pub fn make(s:&RegionState)->(Vec<Route>,Vec<Placement>){
 let mut exits:Vec<_>=s.units.iter().filter(|u|u.id==interchange::UNIT).map(|u|Placement{city:1026,position:u.position,rotation:u.rotation}).collect();
 exits.sort_by(|a,b|b.position[0].total_cmp(&a.position[0])); assert_eq!(exits.len(),2);
 // A third normal city-road stub on the level south-eastern plain replaces
 // the old intercity-only transfer. Its road edge faces the waterfront.
 exits.push(Placement{city:1026,position:[1348.,-956.,-855.],rotation:[0.,1.,0.,-1.,0.,0.,0.,0.,1.]});
 let mut rs=vec![];let path=|n,x,y|trace(&s.curves,n,[x,y,0.]);
 let mut west=path(3,-3648.,4060.);west[0][1]=4096.;
 *west.last_mut().unwrap()=local(&exits[1],128.,88.);
 // Bound the old cliff descent. Pin both terminals to the original junctions.
 let mut distance=vec![0.0];
 for p in west.windows(2){distance.push(distance.last().unwrap()+dist(p[0],p[1]));}
 let orig=west.clone();
 for (i,p) in west.iter_mut().enumerate(){
  let mut lo=f32::NEG_INFINITY;let mut hi=f32::INFINITY;
  for (j,a) in orig.iter().enumerate(){
   let delta=(distance[i]-distance[j]).abs()*0.177;
   lo=lo.max(a[2]-delta);hi=hi.min(a[2]+delta);
  }
  p[2]=(lo+hi)*0.5;
 }
 assert_eq!(west[0],orig[0]);assert_eq!(west.last(),orig.last());
 push(&mut rs,HIGHWAY_GROUND,west);
 let mut east=path(11,900.,4096.);east[0][1]=4096.;
 add(&mut east,path(12,900.,3985.));
 *east.last_mut().unwrap()=local(&exits[0],128.,88.);
 push(&mut rs,HIGHWAY_GROUND,east);
 let mut middle=path(31,-1496.,1612.);middle[0]=local(&exits[1],-128.,88.);
 add(&mut middle,path(0,-948.,646.));
 middle.extend([[502.,-1540.,-855.],[592.,-1546.,-855.],[749.,-1544.,-855.],[887.,-1521.,-855.],[1012.,-1475.,-855.],[1120.,-1403.,-855.],[1199.,-1304.,-855.],[1246.,-1192.,-855.],local(&exits[2],-128.,88.)]);
 push(&mut rs,HIGHWAY_GROUND,middle);
 let mut right=path(26,1208.,-742.);right[0]=[1242.,-727.,-855.];right.insert(0,local(&exits[2],128.,88.)); *right.last_mut().unwrap()=local(&exits[0],-128.,88.);
 push(&mut rs,HIGHWAY_GROUND,right);
 for (i,e) in exits.iter().enumerate(){
  let center=local(e,0.,88.);
  for p in [local(e,-128.,88.),local(e,128.,88.),local(e,0.,-40.)]{push(&mut rs,interchange::INTERNAL,vec![center,p]);}
  let end=if i<2{*path(if i==0{25}else{30},local(e,0.,-40.)[0],local(e,0.,-40.)[1]).last().unwrap()}else{local(e,0.,-200.)};
  push(&mut rs,interchange::CITY_ROAD,vec![local(e,0.,-40.),end]);
 }
 // Keep the original rail grades and the separate grade-crossing segments.
 for (n,x,y) in [(9,3777.,4090.),(17,1101.,3997.),(18,972.,3994.),(16,825.,3994.),(8,657.,3994.),(15,-3377.,2105.),(19,-3376.,1925.),(14,-3417.,1769.),(13,-3441.,1622.),(7,-983.,-799.),(10,-983.,-799.)]{
  let id=s.curves.iter().find(|c|c.path==n).unwrap().entry_id;
  let mut pts=path(n,x,y);if n==9{pts[0][1]=4096.;}push(&mut rs,id,pts)
 }
 let mut main=path(4,4039.,2567.); main[0][0]=4096.;main.last_mut().unwrap()[1]=-4096.;
 for (n,x,y) in [(5,2204.,1700.),(6,1757.,-2928.)]{
  let mut sh=path(n,x,y);
  for v in &mut sh{v[2]=-863.;}
  let (k,j)=sh.iter().enumerate().flat_map(|(k,_)|(0..main.len()).map(move|j|(k,j))).min_by(|&(a,b),&(c,d)|dist(sh[a],main[b]).total_cmp(&dist(sh[c],main[d]))).unwrap();
  push(&mut rs,SHIPPING_SHORE,vec![main[j],sh[k]]); push(&mut rs,SHIPPING_SHORE,sh)
 }
 push(&mut rs,SHIPPING_MAIN,main);
 // Paths can only share junctions at their endpoints.
 let mut count=std::collections::BTreeMap::new();
 for r in &rs{for p in &r.vertices{*count.entry(p.map(f32::to_bits)).or_insert(0)+=1;}}
 let mut split=vec![];
 for r in rs{let mut start=0;
  for j in 1..r.vertices.len(){
   if count[&r.vertices[j].map(f32::to_bits)]>1 || j+1==r.vertices.len(){
    push(&mut split,r.entry_id,r.vertices[start..=j].to_vec());start=j;
   }
  }
 }
 (split,exits)
}
pub fn along(r:&Route,d:f32)->Pt{let p=r.vertices[0];let q=r.vertices[1];let mut len=0.;
 for pair in r.vertices.windows(2){let part=dist(pair[0],pair[1]);if len+part>=d{return std::array::from_fn(|k|pair[0][k]+(pair[1][k]-pair[0][k])*(d-len)/part)}len+=part;}
 panic!("short path {p:?} {q:?}")}

