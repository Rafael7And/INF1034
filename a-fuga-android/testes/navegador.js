const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const R=path.join(__dirname,'..');
const T={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.jpg':'image/jpeg','.woff2':'font/woff2'};
exports.abrir=async(o={})=>{const sv=http.createServer((q,r)=>{const p=path.join(R,decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html'));fs.readFile(p,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(p)]||'text/plain'});r.end(d)})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const c=await b.newContext({viewport:{width:1067,height:600},...o});const p=await c.newPage();p.erros=[];p.on('pageerror',e=>p.erros.push(e.stack));p.on('console',m=>{if(m.type()==='error')p.erros.push(m.text())});
await p.goto(`http://localhost:${sv.address().port}/`);await p.waitForFunction('window.pronto',null,{timeout:60000}).catch(()=>{});return{p,c,fim:async()=>{await b.close();sv.close()}}};
