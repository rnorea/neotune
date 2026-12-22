const deviceId = ()=>{
  const key = 'neotune-device-id'

  const device = localStorage.getItem(key)
  // console.log('dev: ', device)
  if(device)  return device

  const newDevice = crypto.randomUUID();
  localStorage.setItem(key, newDevice)
  // console.log('new: ', newDevice)
  return newDevice
}


let selectedType = 'audio';
let currentVideoId = null;
let currentVideoSource = null


function updateBadge() {
  const fmt = document.getElementById('format-select').value;
  document.getElementById('format-badge').textContent = `${selectedType}/${fmt}`;
}
updateBadge()


function formatFilename(videoId, type, format) {
  return `${videoId}_${type}.${format}`;
}

// disable and remove class functions
function disableElement(element, dis=true){
  if(dis) element.classList.add('disabled-dim')
  else element.classList.remove('disabled-dim')
}
function disableControllers(dis=true){
  const controllers = document.querySelectorAll('.row')
  if(dis) controllers.forEach(e=>e.classList.add('disabled-dim'))
  else controllers.forEach(e=>e.classList.remove('disabled-dim'))


}
function disabledDownloader(dis=true){
  const downloader = document.getElementById('download-btn')

  if(dis){
    downloader.classList.add('disabled-dim')
    downloader.innerText = 'Unable to download'
  }else {
    downloader.classList.remove('disabled-dim')
    downloader.innerText = 'Download'
  }
}
function removeClass(container, className){
  if(container.classList.contains(className)){

    container.classList.remove(className)

    const tempClass = `temp-${className}`
    container.classList.add(tempClass)

    setTimeout(()=>{
      container.classList.remove(tempClass)
      
    }, 600)
  }
}


// loader loading
function loading({status=null, show=null, limit=null}){

  const container = document.getElementById('loader-container');
  const statusText = document.getElementById('status-text');
  
  // if (container && statusText) {
  //   container.classList.add('finished');
  //   statusText.textContent = 'Complete!';
  // }
  if(show !== null){
    if(show) {
      removeClass(container, 'fail')
      removeClass(container, 'success')

      statusText.textContent = 'Processing!'; 
      container.classList.add('show')
    }
    else container.classList.remove('show')
  }

  if(status !== null){
    if (status){
      removeClass(container, 'fail')
      container.classList.add('success');

      statusText.textContent = 'Complete!'; 
      
    }else{
      removeClass(container, 'success')
      container.classList.add('fail');

      statusText.textContent = 'Process Fail!';
    }
  }
  if(limit!==null){
    removeClass(container, 'success')
    container.classList.add('fail');
    if(!limit.duplicate){
      console.log('double')
      let limitMinute = 1
      if(limit['15']) limitMinute = 15
      statusText.innerText = `You've reached limit.\n(${limitMinute}mn cooldown)`;
      return
    }
    
    statusText.innerText = `This media is sent once.\n(5mn cooldown)`;

  }
}

// url related functions
function parseYouTubeUrl(rawUrl) {
  if (!rawUrl || typeof rawUrl !== 'string') return null;

  try {
    // 1. Sanitize input: Ensure it has a protocol
    const sanitizedUrl = /^https?:\/\//i.test(rawUrl) ? rawUrl : `https://${rawUrl}`;
    const url = new URL(sanitizedUrl);

    // 2. Validate hostname
    const isYouTube = ['youtube.com', 'www.youtube.com', 'm.youtube.com', 'youtu.be', 'www.youtu.be']
      .includes(url.hostname.toLowerCase());
    
    if (!isYouTube) return null;

    let videoId = null;
    let playlistId = null;

    // 3. Extract Playlist ID if present
    if (url.searchParams.has('list')) {
      playlistId = url.searchParams.get('list');
    }

    // 4. Extract Video ID from query parameters (?v=...)
    if (url.searchParams.has('v')) {
      videoId = url.searchParams.get('v');
    }

    // 5. Extract Video ID from short domain paths (youtu.be/abc)
    if (!videoId && url.hostname.includes('youtu.be')) {
      videoId = url.pathname.substring(1).split('/')[0];
    }

    // 6. Extract Video ID from nested paths (/embed/xyz, /shorts/xyz, /live/xyz)
    if (!videoId) {
      const pathRegex = /\/(?:embed|shorts|live|v)\/([a-zA-Z0-9_\-]+)/;
      const pathMatch = url.pathname.match(pathRegex);
      if (pathMatch && pathMatch[1]) {
        videoId = pathMatch[1];
      }
    }

    // 7. Intelligent Return Composition
    if (videoId && playlistId) {
      return { type: 'mixed', videoId, playlistId };
    } else if (videoId) {
      return { type: 'video', id: videoId };
    } else if (playlistId) {
      return { type: 'playlist', id: playlistId };
    }

  } catch (error) {
    return null;
  }


  return null;
}
function get_embeded_url(mediaInfo){

    let targetVideoId = '';
    let embedUrl = '';

    if (mediaInfo.type === 'mixed') {
      targetVideoId = mediaInfo.videoId;
      embedUrl = `https://www.youtube.com/embed/${targetVideoId}?rel=0&modestbranding=1`;
    } else if (mediaInfo.type === 'playlist') {
      targetVideoId = null;
      embedUrl = `https://www.youtube.com/embed/videoseries?list=${mediaInfo.id}&modestbranding=1`;
    } else {
      targetVideoId = mediaInfo.id;
      embedUrl = `https://www.youtube.com/embed/${targetVideoId}?rel=0&modestbranding=1`;
    }

    return {'embedUrl': embedUrl, 'targetVideoId': targetVideoId}
}
function updateIframe(embedUrl){
  try {
    const iframe = document.getElementById('yt-iframe');
    const iframe_text = document.getElementById('iframe-placeholder-text')

//     iframe.src = 'about:blank';
// 
//     iframe.src = embedUrl;
    if(embedUrl === 'clear'){
      iframe.src = ''
    }
    if (iframe.src !== embedUrl) {
      iframe.src = embedUrl; // ✅ single assignment, no double-load
    } 
    iframe_text.innerText = '';
    // disableControllers(false)
    

  } catch(err) {
    iframe_text.innerText = 'YouTube preview failed';
    // disableControllers()

    console.warn('YouTube load failed:', err);
  }
}

function getUrlSource(url) {
  let hostname;
  try {
    hostname = new URL(url).hostname.toLowerCase();
  } catch (e) {
    return "invalid";
  }

  if (hostname.startsWith("www.")) {
    hostname = hostname.slice(4);
  }

  const domainMap = {
    "youtube.com": "youtube",
    "youtu.be": "youtube",
    "m.youtube.com": "youtube",
    "music.youtube.com": "youtube",
    "tiktok.com": "tiktok",
    "instagram.com": "instagram",
    "facebook.com": "facebook",
    "fb.watch": "facebook",
    "twitter.com": "twitter",
    "x.com": "twitter",
  };

  for (const [domain, source] of Object.entries(domainMap)) {
    if (hostname === domain || hostname.endsWith("." + domain)) {
      return source;
    }
  }

  return "other";
}
function handleUrlInput(element){

  const url = element.value.trim();
  if (!url){
    disableControllers()
    currentVideoSource = null
    currentVideoId = null
    return
  }
  disableControllers(false)
  currentVideoSource = getUrlSource(url)
  if(currentVideoSource==='youtube'){
    const mediaInfo = parseYouTubeUrl(url);
    const t = document.getElementById('iframe-placeholder-text')  

    if (!mediaInfo) {
      t.innerText = 'Invalid URL'
      t.style.backgroundColor = 'rgba(255, 255, 255, 0.7)'
      t.style.color = 'var(--sage-dark)'
      setTimeout(() => {
        if(currentVideoId){
          t.innerText = ''
          t.style.backgroundColor = 'transparent'
        }else{
          t.innerText = 'No Video'
          t.style.backgroundColor = 'var(--bg-blue-dim)'
        }
      }, 3000);
      return;
    }
    const {embedUrl, targetVideoId} = get_embeded_url(mediaInfo)

    updateIframe(embedUrl)

    
    t.style.backgroundColor = 'rgba(51, 51, 51, 0)'
    currentVideoId = targetVideoId; 
  }
  
  
}

// user input
document.getElementById('url-input').addEventListener('change', (e) => {
  handleUrlInput(e.target)
});
document.getElementById('preview-btn').addEventListener('click', () => {
    // const urlInput = document.getElementById('url-input');
    handleUrlInput(document.getElementById('url-input'))
  }
);

// options related functions
document.querySelectorAll('.toggle-btn[data-type]').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.toggle-btn[data-type]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    selectedType = btn.dataset.type;

    const sel = document.getElementById('format-select');
    sel.innerHTML = '';

    const formats = selectedType === 'audio'
      ? [
          ['mp3',  'MP3'],
          // ['ogg',  'OGG — Vorbis'],
          // ['wav',  'WAV — Lossless']
        ]
      : [
          ['mp4',  'MP4'],
          // ['webm', 'WebM — VP9'],
          // ['mov',  'MOV — QuickTime']
        ]

    formats.forEach(([val, label]) => {
      const opt = document.createElement('option');
      opt.value = val; opt.textContent = label;
      sel.appendChild(opt);
    });

    updateBadge();
  });
});
document.getElementById('format-select').addEventListener('change', updateBadge);


// downloader temp link
function downloadLink(blob, filename){
  const downloadUrl = window.URL.createObjectURL(blob);

  // downloder
  const download_element = document.createElement('a');
  download_element.href = downloadUrl;
  download_element.download = filename;
  document.body.appendChild(download_element);
  download_element.click();

  document.body.removeChild(download_element);
  window.URL.revokeObjectURL(downloadUrl);
}
// download req
async function downloadRequest({user_id, format, selectedType,title, size}){
  // const filename = title.slice(0,150)+'.'+format
    const filename = title.slice(0,150)

  // prepare download box
  document.getElementById('result-box').style.display = 'flex'
  document.getElementById('result-filename').innerText = filename
  document.getElementById('result-filename-format').innerText = `.${format}`
  document.getElementById('result-size').innerText = `${size} MB`
 
  // pre fetch the proccessed media
  let fileres = null
  let blob = null
  try{
    fileres = await fetch('/api/download', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ 
        'user_id': user_id, 
        'format_type': format,
        'media_type': selectedType,
        'title': title
      })
    });
    
    if (fileres.ok) {
      blob = await fileres.blob()
      // console.log('Media arrived')
    }   

  }catch(e){
    disabledDownloader()
    console.error('Not found. Error: ', e)
    return false
  }

  // download btn
  const downloadBtn = document.getElementById('download-btn')
  // use .onclick cuz it overwrite the previous click callback 
  // addEventListener('click') stacks the callbacks, not a good practice
  downloadBtn.onclick = async () => {
    if (fileres && blob){
      downloadLink(blob, filename)
    }else{
      throw new Error('Failed to fetch the file from server.');
      // remove the disable class from downlaod btn
      disabledDownloader()
    }   
  }   
}
// error feedback
function errorFeedback(message){

  loading({status:false})
  if (message) document.getElementById('status-text').textContent = message
  disabledDownloader(false)
  disableControllers(false)

  console.error("Server could not process the URL.")
}
// send fetch
async function processRequest({format, url}){
  loading({show:true})
  try{
    const res = await fetch('/api/process', {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json',
        'X-Device-ID': deviceId()
      },
      body: JSON.stringify({ 
        'url': url, 
        'format_type': format,
        'media_type': selectedType
      })
    });

    if(!res.ok){
      const message = [502, 503].includes(res.status)
        ? (await res.json().catch(() => ({}))).detail
        : null
      setTimeout(()=>{
        errorFeedback(message)
      }, 500)
      return
    }

    const data = await res.json();
    const limit = data.limit
    if(limit && limit.status){
      // console.log('\n\n\nLIMIT\n\n\n')
      setTimeout(() => {
        loading({limit})
        disableControllers(false)
        disabledDownloader(false)
      }, 500);
      
      return
    }

    const user_id = data['user_id']
    const title = data['title']
    const size = data['size']

    const result = {
      user_id, 
      format,
      selectedType, 
      title, 
      size
    }

    downloadRequest(result)

    // 
    
    // set time out to this block to keep them align with the loader ~500ms?
    setTimeout(()=>{
      // console.log('Proccess succeed')
      loading({status:true})
      disableControllers(false)
      disabledDownloader(false)
    }, 500)
    

  }catch(e){    
    errorFeedback()
  }
}
document.getElementById('process-btn').addEventListener('click', async () => {
  if (!currentVideoSource) return;
  if (currentVideoSource === 'youtube' &&!currentVideoId) return

  // console.log('process btn clicked')
  disableControllers()

  const format = document.getElementById('format-select').value;
  const url    = document.getElementById('url-input').value.trim();

  loading({show:true})

  await processRequest({format, url})

  disableControllers(false)


});


// scroll hide on mobile
function onScrollHide(ele, hide=true){
  if(!ele.matches) return

  let lastScroll=0
  window.addEventListener('scroll', ()=>{
    const e = document.getElementById('navbar')
    const c = 'hidden'
    const l=200

    const currentScroll = window.scrollY;
    if (currentScroll > lastScroll && currentScroll > l) {
      e.classList.add(c); 
    } else {
      e.classList.remove(c);
    } 
    lastScroll = currentScroll;
  });

//   function compareY(s){
//     const currentScroll = window.scrollY;
// 
//     if (currentScroll > s.lastScroll && currentScroll > l) {
//       e.classList.add(c); 
//     } else {
//       e.classList.remove(c);
//     }
//     
//     s.lastScroll = currentScroll;
//   }
// 
//   let scroll = {lastScroll: 0}
//   window.addEventListener('scroll', ()=>compareY(scroll))
//   if(hide)
//     window.addEventListener('scroll', ()=>compareY(scroll));
//   else
//     window.removeEventListener('scroll', ()=>compareY(scroll));
}
const mobile = window.matchMedia('max-width: 580px')
mobile.addEventListener('change', onScrollHide)
onScrollHide(mobile)

// medium size layout change
const mq = window.matchMedia('(max-width: 750px)')
function moveEl(e) {
  const cardControl = document.getElementById('card-control')
  const resultBox = document.getElementById('result-box')

  const resultBoxContainer = document.getElementById('result-box-container')
  const cardControlContainer = document.getElementById('card-control-container')

  const controlContainer = document.getElementById('control-container')
  const resultBoxControlContainer = document.getElementById('result-box-control-container')

  if (e.matches) {
    cardControlContainer.append(cardControl)
    resultBoxContainer.append(resultBox)
  } else {
    controlContainer.append(cardControl)
    resultBoxControlContainer.append(resultBox)
  }
}
mq.addEventListener('change', moveEl)
moveEl(mq)


