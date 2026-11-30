const API='https://ycolvxmvcmxfnuicgfay.supabase.co/functions/v1/nkdpk-hub';
const BOARDS_API='https://ycolvxmvcmxfnuicgfay.supabase.co/functions/v1/nkdpk-boards';
const KEYS={hub:{device:'nkdpk.hub.browser.editor.v1',session:'nkdpk.hub.editor.v1'},boards:{device:'nkdpk.browser.editor.v1',session:'nkdpk.boards.editor.v1'}};
const ALLOWED=new Set(['pdf','html','htm','ppt','pptx','ppsx','potx','odp','key']);
const $=id=>document.getElementById(id);
const el=(tag,cls,text)=>{const node=document.createElement(tag);if(cls)node.className=cls;if(text!==undefined)node.textContent=text;return node;};
const button=(text,fn,cls='')=>{const node=el('button',cls,text);node.type='button';node.onclick=fn;return node;};
const getStored=(storage,key)=>{try{return window[storage].getItem(key)||'';}catch{return '';}};
const deviceKey=source=>getStored('localStorage',KEYS[source].device);
const hasOwnerAccess=()=>!!token||!!deviceKey('hub')||!!deviceKey('boards');
let token='',tokenSource='hub',documents=[],queue=[],uploading=false,loading=false,maxBytes=50*1024*1024,keyHint='auto',previewBlob='',previewRequest=0;

function message(text,error=false){$('message').textContent=text;$('message').classList.toggle('error',error);}
function bytes(size){return size>=1024*1024?(size/1024/1024).toFixed(1)+' MB':Math.max(1,Math.ceil(size/1024))+' KB';}
function formatOf(doc){return ['html','htm'].includes(doc.extension)?'html':doc.extension==='pdf'?'pdf':'presentation';}
function dateText(value){if(!value)return 'Not recorded';const date=new Date(value);return Number.isNaN(date.getTime())?'Not recorded':date.toLocaleDateString(undefined,{year:'numeric',month:'short',day:'numeric'});}
function safeURL(value){const url=new URL(value,location.href);if(!['http:','https:'].includes(url.protocol)||url.username||url.password)throw new Error('Document link is not valid.');return url.href;}
function documentURL(doc,download=false){return doc._archive?safeURL(doc.url):`${API}/file/${encodeURIComponent(doc.id)}${download?'?download=1':''}`;}
function link(text,url,download=false){const node=el('a','',text);node.href=safeURL(url);if(download)node.download='';else{node.target='_blank';node.rel='noopener noreferrer';}return node;}
function saveSession(result,source){token=result.token;tokenSource=source;try{sessionStorage.setItem(KEYS[source].session,JSON.stringify(result));}catch{}syncOwner();}
async function unlockKey(key,source='auto',remember=false){
  const candidates=source==='auto'?['hub','boards']:[source];
  for(let i=0;i<candidates.length;i++){
    const candidate=candidates[i];
    const response=await fetch((candidate==='hub'?API:BOARDS_API)+'/unlock',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key}),credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(25000)});
    const result=await response.json().catch(()=>({}));
    if(response.ok&&typeof result.token==='string'){
      saveSession(result,candidate);
      if(remember)try{localStorage.setItem(KEYS[candidate].device,key);}catch{message('Owner access is open for this session. This browser could not remember the key.');}
      syncOwner();return;
    }
    if(response.status===401&&i<candidates.length-1)continue;
    throw new Error(response.status===401?'That editing key was not recognized. Use your private owner shortcut or the existing boards key.':result.error||'Owner access could not be opened. Try again.');
  }
}
async function ensureOwner(){
  if(token)return;
  const source=deviceKey('hub')?'hub':deviceKey('boards')?'boards':null;
  if(!source){openOwner();throw new Error('Open Owner access before uploading or archiving.');}
  await unlockKey(deviceKey(source),source);
}
async function api(path='',{method='GET',body,owner=false,retry=true}={}){
  if(owner)await ensureOwner();
  const headers={};if(owner)headers['x-editor-session']=token;if(body!==undefined)headers['Content-Type']='application/json';
  const response=await fetch(API+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body),credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(45000)});
  const result=await response.json().catch(()=>({error:'The server returned an unreadable response.'}));
  if(response.status===401&&owner&&retry){
    const source=tokenSource;token='';
    try{sessionStorage.removeItem(KEYS[source].session);}catch{}
    if(deviceKey(source)){await unlockKey(deviceKey(source),source);return api(path,{method,body,owner,retry:false});}
    syncOwner();openOwner();throw new Error('Owner access expired. Unlock uploads and try again.');
  }
  if(!response.ok){const error=new Error(result.error||'The document service could not complete this request.');error.status=response.status;throw error;}
  return result;
}
function syncOwner(){
  const owner=hasOwnerAccess();
  $('owner-panel').hidden=!owner;$('archived-control').hidden=!owner;
  $('owner-access').textContent=owner?'Owner access ready':'Owner access';
  $('access-state').textContent=owner?'Uploads publish to the shared hub.':'Browse published documents. Owner access is needed to upload.';
  if(!owner)$('include-archived').checked=false;
  renderDocuments();
}
function openOwner(key='',source='auto'){
  keyHint=source;$('editing-key').value=key;$('owner-error').textContent='';$('owner-dialog').showModal();
}
async function loadDocuments(){
  if(loading)return;loading=true;$('refresh').disabled=true;
  message('Loading documents…');
  const includeArchived=$('include-archived').checked&&hasOwnerAccess();
  const [staticResult,liveResult]=await Promise.allSettled([
    fetch('./catalog.json',{cache:'no-cache'}).then(async response=>{if(response.status===404)return {documents:[]};if(!response.ok)throw new Error('The source archive catalog could not load.');return response.json();}),
    api(includeArchived?'/owner':'',{owner:includeArchived})
  ]);
  const entries=new Map();
  if(staticResult.status==='fulfilled')for(const doc of staticResult.value.documents||[])if(doc.status!=='archived')entries.set(doc.id,{...doc,_archive:true});
  if(liveResult.status==='fulfilled'){
    if(liveResult.value.maxBytes)maxBytes=liveResult.value.maxBytes;
    for(const doc of liveResult.value.documents||[])entries.set(doc.id,{...doc,_archive:false});
  }
  documents=[...entries.values()].sort((a,b)=>String(b.createdAt||b.sourceDate||'').localeCompare(String(a.createdAt||a.sourceDate||'')));
  renderDocuments();
  const failures=[staticResult,liveResult].filter(result=>result.status==='rejected');
  if(failures.length)message(`${documents.length?'Showing the documents that are available. ':''}${failures.map(result=>result.reason.message).join(' ')}`,true);
  else message(`${documents.filter(doc=>doc.status==='active'||!doc.status).length} published documents. Originals stay attached to every entry.`);
  loading=false;$('refresh').disabled=false;
}
function renderDocuments(){
  const term=$('search').value.trim().toLowerCase(),format=$('format').value;
  const shown=documents.filter(doc=>(!format||formatOf(doc)===format)&&(!term||[doc.title,doc.filename,doc.version,doc.notes].join(' ').toLowerCase().includes(term)));
  $('document-count').textContent=`${shown.length} of ${documents.length} documents`;
  $('documents-heading').textContent=$('include-archived').checked?'Document archive':'Published documents';
  $('empty').hidden=!!shown.length;
  $('empty').querySelector('h3').textContent=documents.length?'No matching documents.':'No documents yet.';
  $('empty-copy').textContent=documents.length?'Try another title, version or format.':'Published uploads will appear here. Use Owner access to add the first file.';
  const fragment=document.createDocumentFragment();
  for(const doc of shown){
    const row=el('article','document '+(doc.status||'active'));
    row.append(el('div','file-badge',String(doc.extension||'FILE').toUpperCase()));
    const detail=el('div');detail.append(el('h3','document-title',doc.title||doc.filename),el('p','document-filename',`${doc.filename} · ${bytes(doc.size||0)}`));
    const meta=el('div','document-meta');
    meta.append(el('span','',doc.version?`Version ${doc.version}`:'Version not recorded'),el('span','',doc.sourceDate?`Source date ${doc.sourceDate}`:'Source date not recorded'));
    if(doc._archive)meta.append(el('span','state','Source archive'));
    else meta.append(el('span','',`Uploaded ${dateText(doc.createdAt)}`));
    if(doc.status&&doc.status!=='active')meta.append(el('span','state',doc.status==='pending'?'Pending upload':'Permanently archived'));
    detail.append(meta);
    if(doc.notes)detail.append(el('p','document-notes',doc.notes));
    const actions=el('div','document-actions');
    if(!doc.status||doc.status==='active'){
      try{
        if(formatOf(doc)==='html')actions.append(button('Preview HTML',()=>previewHTML(doc)));
        else if(formatOf(doc)==='pdf')actions.append(link('Open PDF ↗',documentURL(doc)));
        actions.append(link('Download original',documentURL(doc,true),true));
      }catch{actions.append(el('span','','Original link unavailable.'));}
    }
    if(!doc._archive&&hasOwnerAccess()&&doc.status==='pending')actions.append(button('Finish pending upload',()=>completePending(doc)));
    if(!doc._archive&&hasOwnerAccess()&&doc.status!=='archived')actions.append(button('Permanently archive',()=>archiveDocument(doc),'archive'));
    detail.append(actions);row.append(detail);fragment.append(row);
  }
  $('documents').replaceChildren(fragment);
}
async function previewHTML(doc){
  const request=++previewRequest;
  $('preview-title').textContent=doc.title||doc.filename;$('preview-detail').textContent=[doc.filename,doc.version].filter(Boolean).join(' · ');
  $('preview-download').href=documentURL(doc,true);$('preview-download').download='';
  $('html-preview').removeAttribute('src');$('html-preview').srcdoc='<p style="font:16px sans-serif;padding:24px">Loading document…</p>';
  $('preview-dialog').showModal();
  try{
    const sourceURL=documentURL(doc),sourceOrigin=new URL(sourceURL).origin;
    const response=await fetch(sourceURL,{credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(45000)});
    if(!response.ok)throw new Error('This document could not be previewed. Download the original to open it.');
    const source=await response.text();
    if(request!==previewRequest)return;
    const parsed=new DOMParser().parseFromString(source,'text/html');
    const policy=parsed.createElement('meta');policy.httpEquiv='Content-Security-Policy';
    policy.content=`default-src 'none'; script-src 'unsafe-inline' https: blob: ${sourceOrigin}; style-src 'unsafe-inline' https: ${sourceOrigin}; img-src https: data: blob: ${sourceOrigin}; font-src https: data: ${sourceOrigin}; media-src https: data: blob: ${sourceOrigin}; connect-src 'none'; frame-src 'none'; object-src 'none'; base-uri ${sourceOrigin}; form-action 'none'`;
    for(const base of parsed.querySelectorAll('base'))base.remove();
    const base=parsed.createElement('base');base.href=sourceURL;parsed.head.prepend(base);
    parsed.head.prepend(policy);
    if(previewBlob)URL.revokeObjectURL(previewBlob);
    previewBlob=URL.createObjectURL(new Blob(['<!doctype html>\n'+parsed.documentElement.outerHTML],{type:'text/html;charset=utf-8'}));
    $('html-preview').removeAttribute('srcdoc');$('html-preview').src=previewBlob;
  }catch(error){
    if(request!==previewRequest)return;
    $('html-preview').srcdoc='<p style="font:16px sans-serif;padding:24px">Preview unavailable. Download the original to open this document.</p>';
    $('preview-detail').textContent=error.message;
  }
}
async function archiveDocument(doc){
  $('archive-title').textContent='Permanently archive this document?';
  $('archive-copy').textContent=`“${doc.title||doc.filename}” will disappear from the public hub and cannot be restored here. Uploading this same file again will not bring it back.`;
  const dialog=$('archive-dialog');dialog.returnValue='';dialog.showModal();
  const confirmed=await new Promise(resolve=>dialog.addEventListener('close',()=>resolve(dialog.returnValue==='archive'),{once:true}));
  if(!confirmed)return;
  try{await api(`/${encodeURIComponent(doc.id)}/archive`,{method:'POST',owner:true});await loadDocuments();message('Document permanently archived. It is no longer available from the public hub.');}
  catch(error){message(error.message,true);}
}
async function completePending(doc){
  try{await api('/complete',{method:'POST',body:{id:doc.id},owner:true});await loadDocuments();message('Upload completed and published to the hub.');}
  catch(error){message(error.message,true);}
}
function addFiles(files){
  if(!hasOwnerAccess()){openOwner();return;}
  const errors=[];
  for(const file of files){
    const extension=file.name.split('.').pop().toLowerCase();
    if(!ALLOWED.has(extension)){errors.push(`${file.name}: choose a supported document format.`);continue;}
    if(file.size<12||file.size>maxBytes){errors.push(`${file.name}: files must be between 12 bytes and ${bytes(maxBytes)}.`);continue;}
    if(queue.some(item=>item.file.name===file.name&&item.file.size===file.size&&item.file.lastModified===file.lastModified)){errors.push(`${file.name} is already in this queue.`);continue;}
    queue.push({queueId:crypto.randomUUID(),file,title:file.name.replace(/\.[^.]+$/,'').replace(/_/g,' '),version:'',sourceDate:'',notes:'',status:'queued',progress:0,error:'',id:null,stored:false,signed:null});
  }
  renderQueue();
  message(errors.length?errors.join(' '):`${queue.filter(item=>item.status==='queued').length} files ready. Check each file’s details, then choose Upload to hub.`,!!errors.length);
}
function field(label,value,onInput,{type='text',maxLength=180}={}){
  const wrapper=el('label','',label),input=el(type==='textarea'?'textarea':'input');
  if(type!=='textarea')input.type=type;else input.rows=2;
  input.value=value;input.maxLength=maxLength;input.disabled=uploading;input.oninput=()=>onInput(input.value);wrapper.append(input);return wrapper;
}
function renderQueue(){
  const fragment=document.createDocumentFragment();
  for(const item of queue){
    const row=el('article','queue-item');row.dataset.queueId=item.queueId;
    const top=el('div','queue-top'),name=el('div');name.append(el('strong','',item.file.name),el('span','',bytes(item.file.size)));
    const remove=button('Remove',()=>{queue=queue.filter(candidate=>candidate!==item);renderQueue();});remove.disabled=uploading;top.append(name,remove);row.append(top);
    const fields=el('div','queue-fields');
    for(const node of [field('Title',item.title,value=>item.title=value),field('Version (optional)',item.version,value=>item.version=value,{maxLength:80}),field('Source date (optional)',item.sourceDate,value=>item.sourceDate=value,{type:'date'}),field('Notes (optional)',item.notes,value=>item.notes=value,{type:'textarea',maxLength:4000})])fields.append(node);
    fields.lastChild.classList.add('notes-field');
    if(item.status==='published'||item.id)for(const input of fields.querySelectorAll('input,textarea'))input.disabled=true;
    row.append(fields);
    const status=el('div','queue-status'),copy=el('p');copy.dataset.status='true';status.append(copy);row.append(status);
    const progress=el('progress');progress.max=100;progress.value=item.progress;progress.hidden=item.status!=='uploading';row.append(progress);
    fragment.append(row);
  }
  $('queue').replaceChildren(fragment);$('queue-actions').hidden=!queue.length;
  for(const item of queue)updateQueueStatus(item);
  syncQueueActions();
}
function updateQueueStatus(item){
  const row=[...$('queue').children].find(node=>node.dataset.queueId===item.queueId);if(!row)return;
  const copy=row.querySelector('[data-status]');
  copy.textContent=item.status==='published'?'Published to hub':item.status==='uploading'?`Uploading ${item.progress}%`:item.status==='verifying'?'Verifying and publishing…':item.status==='error'?item.error:'Ready to upload';
  const progress=row.querySelector('progress');progress.hidden=item.status!=='uploading';progress.value=item.progress;
}
function syncQueueActions(){
  const ready=queue.filter(item=>item.status==='queued'||item.status==='error').length,done=queue.filter(item=>item.status==='published').length;
  $('queue-summary').textContent=`${ready} ready · ${done} published`;
  $('upload-all').disabled=uploading||!ready;$('upload-all').textContent=uploading?'Uploading…':queue.some(item=>item.status==='error')?'Retry / upload remaining':'Upload to hub';
  $('clear-queue').disabled=uploading||!done;$('choose-files').disabled=uploading;
}
function putFile(item,signed){
  return new Promise((resolve,reject)=>{
    const url=new URL(signed.uploadUrl);
    if(url.protocol!=='https:'||url.origin!==new URL(API).origin){reject(new Error('The upload service returned an invalid storage URL.'));return;}
    const request=new XMLHttpRequest();request.open(signed.method||'PUT',url.href);request.timeout=180000;request.withCredentials=false;
    for(const [key,value]of Object.entries(signed.headers||{}))request.setRequestHeader(key,value);
    request.upload.onprogress=event=>{if(event.lengthComputable){item.progress=Math.round(event.loaded/event.total*100);updateQueueStatus(item);}};
    request.onerror=()=>reject(new Error('Upload connection failed. Try again.'));
    request.ontimeout=()=>reject(new Error('Upload timed out. Try again.'));
    request.onload=()=>request.status>=200&&request.status<300?resolve():reject(new Error(`File transfer failed (${request.status}). Try again.`));
    request.send(item.file);
  });
}
async function uploadAll(){
  if(uploading)return;
  try{await ensureOwner();}catch(error){message(error.message,true);return;}
  uploading=true;renderQueue();
  const pending=queue.filter(item=>item.status==='queued'||item.status==='error');
  let completed=0;
  for(const item of pending){
    try{
      if(!item.stored){
        item.status='uploading';item.progress=0;item.error='';updateQueueStatus(item);
        const signed=item.signed||await api('/upload-url',{method:'POST',owner:true,body:{filename:item.file.name,size:item.file.size,title:item.title.trim()||item.file.name,version:item.version.trim(),sourceDate:item.sourceDate||null,notes:item.notes,replacesId:null}});
        item.signed=signed;
        item.id=signed.id;await putFile(item,signed);item.stored=true;
      }
      item.status='verifying';updateQueueStatus(item);
      await api('/complete',{method:'POST',owner:true,body:{id:item.id}});
      item.status='published';item.progress=100;completed++;updateQueueStatus(item);
    }catch(error){item.status='error';item.error=error.message;updateQueueStatus(item);}
  }
  uploading=false;renderQueue();await loadDocuments();
  const failed=pending.filter(item=>item.status==='error').length;
  message(`${completed} file${completed===1?'':'s'} published to the hub.${failed?` ${failed} could not finish; their details remain in the queue for retry.`:''}`,!!failed);
}

$('owner-access').onclick=()=>openOwner();
$('close-owner').onclick=()=>{$('owner-dialog').close();$('editing-key').value='';};
$('owner-dialog').addEventListener('close',()=>{$('editing-key').value='';keyHint='auto';});
$('owner-form').onsubmit=async event=>{
  event.preventDefault();$('unlock').disabled=true;$('owner-error').textContent='';
  try{await unlockKey($('editing-key').value.trim(),keyHint,$('remember-access').checked);$('owner-dialog').close();message('Owner access is open. Choose files to upload, or manage published documents.');}
  catch(error){$('owner-error').textContent=error.message;}
  finally{$('unlock').disabled=false;}
};
$('choose-files').onclick=()=>$('files').click();
$('files').onchange=event=>{addFiles([...event.target.files]);event.target.value='';};
for(const event of ['dragenter','dragover'])$('drop-zone').addEventListener(event,e=>{e.preventDefault();if(!uploading)$('drop-zone').classList.add('drag-over');});
$('drop-zone').addEventListener('dragleave',event=>{if(!$('drop-zone').contains(event.relatedTarget))$('drop-zone').classList.remove('drag-over');});
$('drop-zone').addEventListener('drop',event=>{event.preventDefault();$('drop-zone').classList.remove('drag-over');if(!uploading)addFiles([...event.dataTransfer.files]);});
window.addEventListener('dragover',event=>{if(event.dataTransfer?.types.includes('Files'))event.preventDefault();});
window.addEventListener('drop',event=>{if(event.dataTransfer?.types.includes('Files'))event.preventDefault();});
$('upload-all').onclick=uploadAll;
$('clear-queue').onclick=()=>{queue=queue.filter(item=>item.status!=='published');renderQueue();};
$('filters').onsubmit=event=>event.preventDefault();
$('search').oninput=renderDocuments;$('format').onchange=renderDocuments;
$('include-archived').onchange=()=>void loadDocuments();$('refresh').onclick=()=>void loadDocuments();
$('close-preview').onclick=()=>$('preview-dialog').close();
$('preview-dialog').addEventListener('close',()=>{previewRequest++;$('html-preview').removeAttribute('src');$('html-preview').removeAttribute('srcdoc');if(previewBlob){URL.revokeObjectURL(previewBlob);previewBlob='';}});
window.addEventListener('beforeunload',event=>{if(uploading){event.preventDefault();event.returnValue='';}});
for(const source of ['hub','boards']){
  try{const saved=JSON.parse(getStored('sessionStorage',KEYS[source].session)||'null');if(saved?.token&&saved.expiresAt>Date.now()){token=saved.token;tokenSource=source;break;}}catch{}
}
let shortcutKey='';
if(location.hash.startsWith('#edit=')){try{shortcutKey=decodeURIComponent(location.hash.slice(6));}catch{}history.replaceState(null,'',location.pathname+location.search);}
syncOwner();void loadDocuments();
if(shortcutKey)openOwner(shortcutKey,'hub');
