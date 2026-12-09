// Language versions of every page: /es/, /fr/, /it/, /zh/ (English stays at the root).
// usage: node lang_pages.js <lang> <files...>
//   lang = en : patch the root pages in place (English is fixed, the picker opens the other language URL)
//   lang = es|fr|it|zh : write <lang>/<file> with the text of that language already in the HTML
const fs=require('fs'),vm=require('vm'),path=require('path');
const LANGS=['en','es','fr','it','zh'];
const lang=process.argv[2],files=process.argv.slice(3);
function getT(s){const i=s.indexOf('const T={');if(i<0)return null;let d=0,j=i+8;for(;j<s.length;j++){const c=s[j];if(c==='"'||c==="'"||c==='`'){const q=c;j++;while(j<s.length&&s[j]!==q){if(s[j]==='\\')j++;j++}continue}if(c==='{')d++;else if(c==='}'){d--;if(d===0)break}}return {start:i+8,end:j+1,src:s.slice(i+8,j+1)}}
function url(l,f){const p=f==='index.html'?'':f;return l==='en'?'/'+p:'/'+l+'/'+p}
let n=0,swapped=0;
for(const f of files){
  let s=fs.readFileSync(f,'utf8');const t=getT(s);if(!t)continue;
  const T=vm.runInNewContext('('+t.src+')');
  // 1. the language picker opens the page in the chosen language
  const map={};for(const l of LANGS)map[l]=url(l,f);
  const sv=/let saved="en"; try\{saved=localStorage\.getItem\('mrt-lang'\)\|\|"en"\}catch\(e\)\{\}/;
  if(!sv.test(s)){console.error('no saved-lang line in',f);process.exit(1)}
  s=s.replace(sv,'var LURL='+JSON.stringify(map)+';let saved="'+lang+'";');
  const sl=/function setLang\(l\)\{\s*if\(l===LANG\) return;/;
  if(!sl.test(s)){console.error('no setLang in',f);process.exit(1)}
  s=s.replace(sl,'function setLang(l){\n  if(l===LANG) return;\n  if(LURL[l]){try{localStorage.setItem(\'mrt-lang\',l)}catch(e){}location.href=LURL[l]+location.hash;return}');
  if(lang==='en'){if(f==='index.html'&&!/<html /.test(s.slice(0,600)))s='<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'+s;fs.writeFileSync(f,s);n++;continue}
  // 2. put the text of this language in the HTML (it replaces the English text written by prefill.js)
  const L=T[lang],en=T.en;const a=s.lastIndexOf('<script',s.indexOf('const T={'));
  let head=s.slice(0,a);const tail=s.slice(a);
  const re=/<([a-zA-Z0-9]+)\b[^>]*?\sdata-i="([^"]+)"[^>]*>/g;let out='',last=0,m;
  while((m=re.exec(head))){const tag=m[1],k=m[2],p=m.index+m[0].length;const e=en[k],v=L&&L[k];
    if(typeof e!=='string'||typeof v!=='string'||e===v)continue;
    if(head.startsWith(e,p)&&head.startsWith('</'+tag,p+e.length)){out+=head.slice(last,p)+v;last=p+e.length;re.lastIndex=last;swapped++}}
  head=out+head.slice(last);s=head+tail;
  // 3. files live one folder down: images and scripts are taken from the root
  s=s.replace(/(["'(\s])images\//g,'$1/images/').replace(/'search-index\.js'/g,"'/search-index.js'");
  s=s.replace('<html lang="en">','<html lang="'+lang+'">');
  s=s.replace('id="langFlag" viewBox="0 0 40 40"><use href="#f-en"/>','id="langFlag" viewBox="0 0 40 40"><use href="#f-'+lang+'"/>').replace('id="langCode">EN<','id="langCode">'+lang.toUpperCase()+'<');
  s=s.replace('data-l="en" aria-checked="true"','data-l="en" aria-checked="false"').replace('data-l="'+lang+'" aria-checked="false"','data-l="'+lang+'" aria-checked="true"');
  if(f==='index.html'&&!/<html /.test(s.slice(0,600)))s='<html lang="'+lang+'"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'+s;
  fs.mkdirSync(lang,{recursive:true});fs.writeFileSync(path.join(lang,f),s);n++;
}
console.log('lang',lang,':',n,'pages',lang==='en'?'patched':'written, '+swapped+' texts');
