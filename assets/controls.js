export default function({parentElement:root, data, setTriggerValue}) {
  const status=root.querySelector("span");
  const say=msg=>status.textContent=msg;
  const button=(title,action)=>{
    const el=document.createElement("button");
    el.textContent=title;
    el.onclick=action;
    status.before(el);
    return el;
  };
  let mic, utterance;
  if(data.voice){
    const record=button("Start dictation",()=>{
      const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition;
      if(!Recognition) return say("Dictation is unavailable in this browser. Type instead.");
      if(mic){mic.stop();return;}
      try {
        mic=new Recognition();
        mic.lang=data.lang;
        mic.onerror=e=>say("Dictation failed ("+e.error+"). Check microphone permissions.");
        mic.onresult=e=>setTriggerValue("draft",e.results[0][0].transcript);
        mic.onend=()=>{mic=null;record.textContent="Start dictation";if(status.textContent==="Listening…")say("");};
        mic.start(); say("Listening…");record.textContent="Stop";
      } catch {mic=null;say("Could not start microphone.");}
    });
  } else {
    button("Copy",async()=>{
      try {await navigator.clipboard.writeText(data.text);say("Copied");}
      catch {say("Select the answer and copy it manually.");}
    });
    const play=button("Read aloud",()=>{
      if(!window.speechSynthesis)return say("Speech unavailable.");
      const engine=window.speechSynthesis;
      engine.cancel();
      if(utterance){utterance=null;play.textContent="Read aloud";return;}
      utterance=new SpeechSynthesisUtterance(data.text);
      utterance.lang=data.lang;
      utterance.onend=()=>{utterance=null;play.textContent="Read aloud";};
      utterance.onerror=e=>{utterance=null;play.textContent="Read aloud";if(!["interrupted","canceled"].includes(e.error))say("Voice unavailable.");};
      play.textContent="Stop";
      engine.speak(utterance);
    });
  }
  return ()=>{if(mic)mic.abort();if(utterance)window.speechSynthesis.cancel();root.querySelectorAll("button").forEach(b=>b.remove());};
}
