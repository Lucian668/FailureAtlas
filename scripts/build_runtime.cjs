const fs=require('node:fs'),path=require('node:path');
const base=path.dirname(require.resolve('typescript/package.json'));
const v=JSON.parse(fs.readFileSync(path.join(base,'package.json'),'utf8')).version;if(v!=='5.8.3')throw Error('Unexpected TypeScript version: '+v);
const dest=path.resolve(__dirname,'../website/assets/runtime');fs.mkdirSync(dest,{recursive:true});for(const [source,target] of [['lib/typescript.js','typescript.js'],['LICENSE.txt','typescript-LICENSE.txt'],['ThirdPartyNoticeText.txt','typescript-NOTICES.txt']])fs.copyFileSync(path.join(base,source),path.join(dest,target));console.log('Built TypeScript browser runtime '+v);
