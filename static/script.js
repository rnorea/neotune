
let selectedType = 'video';
let currentVideoId = null;


function updateBadge() {
  const fmt = document.getElementById('format-select').value;
  document.getElementById('format-badge').textContent = `${selectedType} / ${fmt}`;
}

function formatFilename(videoId, type, format) {
  return `${videoId}_${type}.${format}`;
}

// function simulateFileSize() {
//   const sizes = ['12.4 MB', '34.7 MB', '8.1 MB', '58.2 MB', '21.9 MB'];
//   return sizes[Math.floor(Math.random() * sizes.length)];
// }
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
    console.log('here')
  }
}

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

function updateIframe(embedUrl){
  try {
      const iframe = document.getElementById('yt-iframe');
      const iframe_text = document.getElementById('iframe-placeholder-text')

      if (iframe) {
        iframe.src = 'about:blank';

        iframe.src = embedUrl;
        iframe_text.innerText = '';
        disableControllers(false)
        
      }
    } catch(err) {
      iframe_text.innerText = 'YouTube preview failed';
      disableControllers()

      console.warn('YouTube load failed:', err);
    }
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
function loading({status=null, show=null}){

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
}

// const aaa= document.getElementById('loader-container')
// aaa.addEventListener('mouseenter', ()=>{
//   aaa.classList.add('fail')
// })
// aaa.addEventListener('mouseleave', ()=>{
//   aaa.classList.remove('fail')
//   aaa.classList.add('temp')
//   setTimeout(()=>{
//     aaa.classList.remove('temp')
//   }, 500)
// })

function handleUrlInput(element){

  const url = element.value.trim();
  if (!url) return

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

document.getElementById('url-input').addEventListener('change', (e) => {
  handleUrlInput(e.target)
});
// document.getElementById('url-input').addEventListener('change', (e) => {
//     
//     // 2. Use e.target to grab the input element safely
//     const inputElement = e.target;
//     const url = inputElement.value.trim();
//     if (!url) return;
// 
//     const mediaInfo = parseYouTubeUrl(url);
//     const statusBar = document.getElementById('status-bar');
//     const previewBox = document.getElementById('preview-box');
// 
//     // CRITICAL FIX: Check if mediaInfo exists BEFORE reading .id
//     // Otherwise, mediaInfo.id will crash if parseYouTubeUrl returns null
//     if (!mediaInfo) {
//       if (statusBar) {
//         statusBar.textContent = 'Invalid YouTube or Playlist URL';
//       }
//       return;
//     }
// 
//     currentVideoId = mediaInfo.id; 
// 
//     let embedUrl = '';
//     if (mediaInfo.type === 'playlist') {
//       embedUrl = `https://www.youtube.com/embed/videoseries?list=${mediaInfo.id}&modestbranding=1`;
//     } else {
//       embedUrl = `https://www.youtube.com/embed/${mediaInfo.id}?rel=0&modestbranding=1`;
//     }
// 
//     try {
//       const iframe = document.getElementById('yt-iframe');
//       const iframe_text = document.getElementById('iframe-placeholder-text')
//       console.log('')
//       if (iframe) {
//         iframe.src = 'about:blank';
//         setTimeout(() => {
//           iframe.src = embedUrl;
//           
//           // if (previewBox) previewBox.classList.add('show');
//           // previewBox.classList.add('show')
//           iframe_text.innerText = ''
//         }, 50);
//       }
//     } catch(e) {
//       iframe_text.innerText = 'YouTube preview failed'
//       console.warn('YouTube load failed:', e);
//       
// 
//     }
// });

document.getElementById('preview-btn').addEventListener('click', () => {
    // const urlInput = document.getElementById('url-input');
    handleUrlInput(document.getElementById('url-input'))
  }
);

document.querySelectorAll('.toggle-btn[data-type]').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.toggle-btn[data-type]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    selectedType = btn.dataset.type;

    const sel = document.getElementById('format-select');
    sel.innerHTML = '';

    const formats = selectedType === 'video'
      ? [
          ['mp4',  'MP4 — H.264 (universal)'],
          // ['webm', 'WebM — VP9'],
          // ['mov',  'MOV — QuickTime']
        ]
      : [
          ['mp3',  'MP3 — 320kbps'],
          // ['ogg',  'OGG — Vorbis'],
          // ['wav',  'WAV — Lossless']
        ];

    formats.forEach(([val, label]) => {
      const opt = document.createElement('option');
      opt.value = val; opt.textContent = label;
      sel.appendChild(opt);
    });

    updateBadge();
  });
});
document.getElementById('format-select').addEventListener('change', updateBadge);

document.getElementById('process-btn').addEventListener('click', async () => {
  if (!currentVideoId) return;

  console.log('process btn clicked')
  disableControllers()

  const format = document.getElementById('format-select').value;
  const url    = document.getElementById('url-input').value.trim();

  loading({show:true})


  try{
    // const res = await fetch('/api/process', {
    //   method: 'POST',
    //   headers: { 'Content-Type': 'application/json' },
    //   body: JSON.stringify({ 
    //     'url': url, 
    //     'format_type': format,
    //     'media_type': selectedType
    //   })
    // });
    // 
    // const data = await res.json();
    // const user_id = data['user_id']
    // const filename = data['title']
    // const size = data['size']


    // remove settimeout
    setTimeout(() => {
      loading({status:true})
    }, 50);


    // set time out to this block to keep them align with the loader ~500ms?
    setTimeout(()=>{
      console.log('Proccess succeed')
      
      disableControllers(false)
      disabledDownloader(false)

      document.getElementById('result-box').style.display = 'flex'
      document.getElementById('result-filename').innerText = `output.${format}`
      document.getElementById('result-size').innerText = `0 MB`
    }, 500)

    //console.log('Proccess succeed')
    //disableControllers(false)
    //disableElement(false)
    //document.getElementById('result-box').style.display = 'flex'
          // disabledDownloader(false)
    // setTimeout(()=>{
    //       loading({status:true})
    //}, 200)

    // download
    const downloadBtn = document.getElementById('download-btn')
    // use .onclick cuz it overwrite the previous click callback 
    // addEventListener('click') stacks the callbacks, not a good practice
    downloadBtn.onclick = async () => {

      try{
        const fileres = await fetch('/api/download', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ 
            'user_id': user_id, 
            'format_type': format,
            'media_type': selectedType })
        });
        
        if (!fileres.ok){
          throw new Error('Failed to fetch the file from server.');
          // remove the disable class from downlaod btn
          disabledDownloader()
        }
        
        // recieve file from backend
        const blob = await fileres.blob();
        const downloadUrl = window.URL.createObjectURL(blob);

        // downloder
        const download_element = document.createElement('a');
        download_element.href = downloadUrl;
        download_element.download = filename;
        document.body.appendChild(download_element);
        download_element.click();

        document.body.removeChild(download_element);
        window.URL.revokeObjectURL(downloadUrl);


      }catch(e){
        disabledDownloader()
        console.error('Not responding. Error: ', e)
      }
    }   

  }catch(e){    

    setTimeout(()=>{
      console.log('timeout')
      loading({status:false})
      disableControllers(false)
    }, 2000)

    loading({status:false})
    disableControllers(false)
    console.error("Server is not responding")
    return
  }
  

  
});

// init badge
updateBadge();

// const mq = window.matchMedia('(max-width: 800px)')
// 
// function moveEl(e) {
//   const el = document.querySelector('#preview-box')
//   console.log(' mq', mq)
//   if (e.matches) {
//     document.querySelector('.card-1').append(el)
//     
//   } else {
//     document.querySelector('.card-2').append(el)
//   }
// }
// 
// mq.addEventListener('change', moveEl)
// moveEl(mq) // run once on load


// Example: Triggering the finish state after 3 seconds
// setTimeout(() => {
//   const container = document.getElementById('loader-container');
//   const statusText = document.getElementById('status-text');
//   
//   if (container && statusText) {
//     container.classList.add('finished');
//     statusText.textContent = 'Complete!';
//   }
// }, 3000);