const chat=document.querySelector("#chat"),form=document.querySelector("#composer"),message=document.querySelector("#message"),send=document.querySelector("#send"),model=document.querySelector("#model"),provider=document.querySelector("#provider"),geminiModelPicker=document.querySelector("#gemini-model-picker"),mode=document.querySelector("#mode"),statusBox=document.querySelector("#status"),saves=document.querySelector("#saves"),saveName=document.querySelector("#save-name"),fileInput=document.querySelector("#file-input"),fileList=document.querySelector("#file-list");
function status(text="",kind=""){statusBox.textContent=text;statusBox.className="status"+(kind?" "+kind:"")}
function scrollChat(){chat.scrollTop=chat.scrollHeight}
function add(role,text){document.querySelector("#welcome")?.remove();const e=document.createElement("article");e.className="message "+role;const label=document.createElement("span");label.className="label";label.textContent=role==="user"?"You":(provider.value==="ollama"?"Nayan AI · Ollama":"Gemini");const body=document.createElement("div");body.className="message-content";body.textContent=text;e.append(label,body);if(role==="bot")formatMessage(body);chat.appendChild(e);scrollChat();return e}
function formatMessage(body){const raw=body.textContent||"";const re=/```([^\n`]*)\n([\s\S]*?)```/g;let last=0,match,found=false;const frag=document.createDocumentFragment();while((match=re.exec(raw))){found=true;const before=raw.slice(last,match.index);if(before.trim()){const p=document.createElement("p");p.textContent=before.trim();frag.appendChild(p)}const lang=(match[1]||"").trim()||"code";const toolbar=document.createElement("div");toolbar.className="code-toolbar";const langLabel=document.createElement("span");langLabel.textContent=lang;const copy=document.createElement("button");copy.type="button";copy.className="copy-code";copy.textContent="Copy code";copy.addEventListener("click",async()=>{try{await navigator.clipboard.writeText(matchCode.textContent);copy.textContent="Copied";setTimeout(()=>copy.textContent="Copy code",1200)}catch{copy.textContent="Copy unavailable"}});const pre=document.createElement("pre"),code=document.createElement("code");const matchCode=code;code.textContent=match[2];if(/^[\w+#.-]+$/.test(lang))code.className="language-"+lang.toLowerCase();pre.appendChild(code);toolbar.append(langLabel,copy);frag.append(toolbar,pre);last=re.lastIndex}const tail=raw.slice(last);if(tail.trim()||!found){const p=document.createElement("p");p.textContent=tail.trim()||raw;frag.appendChild(p)}body.replaceChildren(frag);if(window.hljs)body.querySelectorAll("pre code").forEach(block=>{try{window.hljs.highlightElement(block)}catch{}})}
function render(history){chat.replaceChildren();if(!history.length){const w=document.createElement("div");w.id="welcome";w.className="welcome-card";w.innerHTML='<div class="welcome-icon" aria-hidden="true">✳</div><h2>What are we working on?</h2><p>Ask a coding question or choose a starting point.</p><div class="prompt-suggestions"><button type="button" data-prompt="Explain this code step by step">Explain some code <span>↗</span></button><button type="button" data-prompt="Help me debug a programming error">Debug an error <span>↗</span></button><button type="button" data-prompt="Suggest ways to improve code readability and performance">Improve my code <span>↗</span></button></div>';chat.appendChild(w);return}history.forEach(pair=>{add("user",pair[0]);add("bot",pair[1])})}
async function api(path,opts={}){opts.headers=Object.assign({"Content-Type":"application/json"},opts.headers||{});const r=await fetch(path,opts);let d;try{d=await r.json()}catch{throw Error("The server returned an unreadable response.")}if(!r.ok||d.ok===false)throw Error(d.error||"Request failed.");return d}
async function init(){try{const m=await api("/api/models");m.models.forEach(x=>{const o=document.createElement("option");o.value=x.id;o.textContent=x.name;model.appendChild(o)});const s=await api("/api/status");provider.value=s.provider||"gemini";geminiModelPicker.hidden=provider.value!=="gemini";model.value=s.model;render((await api("/api/history")).history||[]);await refreshSaves()}catch(e){status(e.message,"error")}}
async function refreshSaves(){const d=await api("/api/saves");saves.replaceChildren();const empty=document.createElement("option");empty.value="";empty.textContent="Choose a saved chat…";saves.appendChild(empty);d.saves.forEach(name=>{const o=document.createElement("option");o.value=name;o.textContent=name;saves.appendChild(o)})}
fileInput.addEventListener("change",()=>{const files=[...fileInput.files];const total=files.reduce((sum,file)=>sum+file.size,0);if(total>100*1024){fileInput.value="";fileList.textContent="Selection too large. Keep all files under 100 KB total.";status("Attached files must total 100 KB or less.","error");return}fileList.textContent=files.length?files.map(file=>file.name).join(", "):"No files attached · 100 KB total";status("")});
form.addEventListener("submit",async e=>{e.preventDefault();const text=message.value.trim();const files=[...fileInput.files];if(!text&&!files.length)return;let combined=text;try{if(files.length){let total=0;const parts=[];for(const file of files){total+=file.size;if(total>100*1024)throw Error("Attached files must total 100 KB or less.");const content=await file.text();if(content.includes("\u0000"))throw Error(file.name+" appears to be a binary file. Please attach a text or code file.");parts.push("\n\n--- Attached file: "+file.name+" ---\n"+content)}combined=(text||"Please analyze the attached file(s).")+parts.join("")}if(combined.length>120000)throw Error("Message and attached text files must be 120,000 characters or less.");add("user",text+(files.length?"\n[Attached: "+files.map(f=>f.name).join(", ")+"]":""));message.value="";fileInput.value="";fileList.textContent="No files attached · 100 KB total";message.style.height="auto";send.disabled=true;status((provider.value==="ollama"?"Ollama is responding…":"Gemini is responding…"),"loading");const analysisMode=mode.value==="analysis";const endpoint=analysisMode?"/api/analyze":"/api/chat";const payload=analysisMode?{source:combined,filename:files[0]?.name||"pasted-code"}:{message:combined,mode:mode.value};const d=await api(endpoint,{method:"POST",body:JSON.stringify(payload)});add("bot",d.message);status("")}catch(x){status(x.message,"error")}finally{send.disabled=false;message.focus()}});
provider.addEventListener("change",async()=>{provider.disabled=true;status("Switching AI provider…","loading");try{const d=await api("/api/provider",{method:"POST",body:JSON.stringify({provider:provider.value})});geminiModelPicker.hidden=d.provider!=="gemini";render(d.history||[]);status("Using "+d.model_name+".")}catch(x){status(x.message,"error");provider.value=provider.value==="ollama"?"gemini":"ollama"}finally{provider.disabled=false}});
model.addEventListener("change",async()=>{model.disabled=true;status("Switching Gemini model…","loading");try{const d=await api("/api/model",{method:"POST",body:JSON.stringify({model:model.value})});render(d.history||[]);status("Using "+d.model_name+".")}catch(x){status(x.message,"error")}finally{model.disabled=false}});
document.querySelector("#clear").addEventListener("click",async()=>{if(!confirm("Start a new conversation? Saved conversations will not be deleted."))return;try{await api("/api/clear",{method:"POST",body:"{}"});render([]);status("New conversation started.")}catch(x){status(x.message,"error")}});
document.querySelector("#save").addEventListener("click",async()=>{try{const d=await api("/api/save",{method:"POST",body:JSON.stringify({name:saveName.value.trim()})});await refreshSaves();saves.value=d.name;status("Saved as "+d.name)}catch(x){status(x.message,"error")}});
document.querySelector("#load").addEventListener("click",async()=>{if(!saves.value){status("Select a saved conversation first.","error");return}if(!confirm("Load this saved conversation? The current unsaved chat will be replaced."))return;try{const d=await api("/api/load",{method:"POST",body:JSON.stringify({name:saves.value})});if(d.provider){provider.value=d.provider;geminiModelPicker.hidden=d.provider!=="gemini"}if((d.provider||"gemini")==="gemini"&&d.model){model.value=d.model}render(d.history||[]);status("Loaded "+d.name)}catch(x){status(x.message,"error")}});
chat.addEventListener("click",e=>{const b=e.target.closest("[data-prompt]");if(b){message.value=b.dataset.prompt;message.focus();message.dispatchEvent(new Event("input"))}});
message.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();form.requestSubmit()}});
message.addEventListener("input",()=>{message.style.height="auto";message.style.height=Math.min(message.scrollHeight,180)+"px"});
init();

// Long-term memory is opt-in and only stores notes explicitly submitted here.
const memoryEnabled=document.querySelector("#memory-enabled");
const memoryContent=document.querySelector("#memory-content");
const memoryList=document.querySelector("#memory-list");
const memoryAdd=document.querySelector("#memory-add");
const memoryClear=document.querySelector("#memory-clear");

async function refreshMemories(){
  const data=await api("/api/memory");
  memoryEnabled.checked=Boolean(data.enabled);
  memoryList.replaceChildren();
  if(!data.memories.length){
    const empty=document.createElement("p");
    empty.className="memory-empty";
    empty.textContent="No saved memories yet.";
    memoryList.appendChild(empty);
    return;
  }
  data.memories.forEach(item=>{
    const row=document.createElement("div");
    row.className="memory-item";
    const text=document.createElement("span");
    text.className="memory-text";
    text.textContent=item.content;
    const edit=document.createElement("button");
    edit.type="button";edit.className="button button-secondary";edit.textContent="Edit";
    edit.addEventListener("click",async()=>{
      const value=window.prompt("Edit this saved memory:",item.content);
      if(value===null)return;
      try{await api("/api/memory/"+item.id,{method:"PUT",body:JSON.stringify({content:value})});await refreshMemories();status("Memory updated.");}
      catch(error){status(error.message,"error");}
    });
    const remove=document.createElement("button");
    remove.type="button";remove.className="button button-secondary";remove.textContent="Delete";
    remove.addEventListener("click",async()=>{
      if(!confirm("Delete this saved memory?"))return;
      try{await api("/api/memory/"+item.id,{method:"DELETE"});await refreshMemories();status("Memory deleted.");}
      catch(error){status(error.message,"error");}
    });
    row.append(text,edit,remove);
    memoryList.appendChild(row);
  });
}
memoryEnabled.addEventListener("change",async()=>{
  memoryEnabled.disabled=true;
  try{
    await api("/api/memory/settings",{method:"POST",body:JSON.stringify({enabled:memoryEnabled.checked})});
    status(memoryEnabled.checked?"Long-term memory enabled.":"Long-term memory disabled.");
  }catch(error){memoryEnabled.checked=!memoryEnabled.checked;status(error.message,"error");}
  finally{memoryEnabled.disabled=false;}
});
memoryAdd.addEventListener("click",async()=>{
  try{
    await api("/api/memory",{method:"POST",body:JSON.stringify({content:memoryContent.value})});
    memoryContent.value="";
    await refreshMemories();
    status("Memory saved.");
  }catch(error){status(error.message,"error");}
});
memoryClear.addEventListener("click",async()=>{
  if(!confirm("Permanently delete all your saved memories?"))return;
  try{await api("/api/memory",{method:"DELETE"});await refreshMemories();status("All saved memories deleted.");}
  catch(error){status(error.message,"error");}
});
refreshMemories().catch(error=>{memoryList.textContent=error.message;});
