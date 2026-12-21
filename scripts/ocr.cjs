const {createWorker}=require('tesseract.js'),fs=require('fs'),path=require('path');
(async()=>{
 const [folder,out]=process.argv.slice(2);
 const files=fs.readdirSync(folder).filter(x=>/\.(png|jpe?g|webp)$/i.test(x)).sort((a,b)=>a.localeCompare(b,'en',{numeric:true}))
 if(!files.length)throw Error('no images');
 fs.mkdirSync(out,{recursive:true})
 const w=await createWorker('chi_sim',1,{langPath:__dirname,cacheMethod:'none',gzip:false})
 try{
 for(const f of files){
  let t=Date.now()
  const {data}=await w.recognize(path.join(folder,f),{},{blocks:true,text:true})
  const lines=data.blocks.flatMap(b=>b.paragraphs.flatMap(p=>p.lines)).map(l=>({text:l.text.trim(),bbox:l.bbox,confidence:l.confidence}))
  const dest=path.join(out,f+'.ocr.json')
  fs.writeFileSync(dest,JSON.stringify({source:f,reviewRequired:true,lines},null,2),{flag:'wx'})
  console.log(f,lines.length,lines.filter(l=>l.confidence<80).length,Date.now()-t)
 }
 }finally{await w.terminate()}
})().catch(e=>{console.error(e);process.exitCode=1})
