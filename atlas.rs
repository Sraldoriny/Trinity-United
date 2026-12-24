use crate::fields::*;
use image::{Rgb,RgbImage};
use sc_map::{transport::*,interchange};
use std::fs;
fn blend(a:[f32;3],b:[f32;3],f:f32)->[f32;3]{std::array::from_fn(|i|a[i]+(b[i]-a[i])*f.clamp(0.,1.))}
pub fn render(h:&[u16],maps:&Maps,routes:&[Route])->Vec<u8>{
 let mut im=RgbImage::new(1024,1024);
 let z=|x:i32,y:i32| (h[(y.clamp(0,1023)*1024+x.clamp(0,1023)) as usize]as f32-4928.)/32.;
 for y in 0..1024{for x in 0..1024{
  let a=z(x,y);let i=(y/2*512+x/2)as usize;
  let noise=((((y*829+x*397)^((x*7723+y*17)*41))&255)as f32)/255.;
  let rgb=if a<0.{
   let shore=if [-4,4].iter().any(|d|z(x+d,y)>=0.||z(x,y+d)>=0.){0.25}else{0.};
   blend([60.,162.,173.],[15.,70.,110.],(-a-8.)/62.-shore+noise*0.034)
  }else{
   let slope=((z(x+1,y)-z(x-1,y)).hypot(z(x,y+1)-z(x,y-1)))/16.;
   let grass=blend([155.,186.,121.],[225.,211.,162.],a/245.);
   let coast=blend([239.,225.,176.],grass,(a-3.)/10.);
   let grove=blend(coast,[30.,99.,74.],maps[&FOREST][i]as f32/46200.*(0.7+noise*0.65));
   let rock=blend(grove,[172.,157.,135.],(slope-0.18)*1.8);
   let light=1.+((z(x+1,y)-z(x-1,y)-z(x,y+1)+z(x,y-1))/45.).clamp(-0.49,0.3)+(noise-0.5)*0.064;
   rock.map(|v|v*light)
  };im.put_pixel(x as u32,1023-y as u32,Rgb(rgb.map(|v|v as u8)));
 }}
 for pass in 0..2{
  for r in routes{
   let highway=interchange::regional(r.entry_id);if !highway && !is_rail_entry(r.entry_id){continue}
   for w in r.vertices.windows(2){
    let delta=(w[1][0]-w[0][0]).hypot(w[1][1]-w[0][1]);
    let n=(delta/1.6).ceil()as usize;
    for k in 0..n{
     let at=|axis:usize|(w[0][axis]+(w[1][axis]-w[0][axis])*k as f32/n as f32)/8.+512.;
     let (x,y)=(at(0),at(1));
     let (radius,c)=match(highway,pass){(true,0)=>(2.2,[84,78,56]),(true,_)=>(1.38,[255,210,90]),(false,0)=>(1.2,[65,67,62]),_=>(0.62,[241,247,231])};
     for j in -2..=2{for i in -2..=2{
      let (u,v)=(x.round()as i32+i,y.round()as i32+j);
      if (0..1024).contains(&u)&&(0..1024).contains(&v)&&(x-u as f32).hypot(y-v as f32)<radius{im.put_pixel(u as u32,1023-v as u32,Rgb(c));}
     }}
    }
   }
  }
 }
 im.save("out/terrain.png").unwrap();
 for (key,n) in [(WATER,"water"),(WIND,"wind"),(COAL,"coal"),(OIL,"oil"),(ORE,"ore"),(FOREST,"forest"),(SOIL,"soil")]{
  let v=&maps[&key];let top=if key==WIND{3}else{65534};
  let img=image::GrayImage::from_fn(512,512,|x,y|image::Luma([(v[((511-y)*512+x)as usize]*255/top)as u8]));
  img.save(format!("out/{n}.png")).unwrap();
 }
 let mut png=std::io::Cursor::new(Vec::new());
 image::DynamicImage::ImageRgb8(im).resize_exact(512,512,image::imageops::FilterType::Lanczos3).write_to(&mut png,image::ImageFormat::Png).unwrap();
 fs::write("out/preview.png",png.get_ref()).unwrap();png.into_inner()
}
