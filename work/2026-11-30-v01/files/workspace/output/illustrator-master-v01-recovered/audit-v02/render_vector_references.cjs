const fs=require('fs'),path=require('path'),sharp=require('source://user-home/node_modules/sharp');
(async()=>{
 const root='source://workspace/output/illustrator-master-v01-recovered';
 const m=JSON.parse(fs.readFileSync(path.join(root,'manifest-v03.json'),'utf8'));const dest=path.join(root,'audit-v02/svg-reference-renders');fs.mkdirSync(dest,{recursive:true});let count=0;
 for(const b of m.artboards)for(const a of b.assets)if(a.type==='vector'){
   const r=a.placed_rect,w=Math.ceil(r[2]*2)-Math.floor(r[0]*2),h=Math.ceil(r[3]*2)-Math.floor(r[1]*2);
   await sharp(path.join(root,a.file),{density:144}).resize(w,h,{fit:'fill'}).flatten({background:'#ffffff'}).png().toFile(path.join(dest,a.id+'.png'));count++;
 }
 console.log(JSON.stringify({rendered:count}));
})();
