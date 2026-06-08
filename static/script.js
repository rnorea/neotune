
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
function disableControllers(dis=true){
  const controllers = document.querySelectorAll('.row')
  if(dis) controllers.forEach(c=>c.classList.add('disabled-dim'))
  else controllers.forEach(c=>c.classList.remove('disabled-dim'))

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

function loading({status=null, show=null}){

  const container = document.getElementById('loader-container');
  const statusText = document.getElementById('status-text');
  
  // if (container && statusText) {
  //   container.classList.add('finished');
  //   statusText.textContent = 'Complete!';
  // }
  if(show !== null){

    if(show) {
      if(container.classList.contains('fail')){
        console.log('fail here')
        container.classList.remove('fail')
        container.classList.add('temp')
        setTimeout(()=>{
          container.classList.remove('temp')
        }, 400)
      }
      container.classList.remove('success')
      container.classList.add('show')
    }
    else container.classList.remove('show')
  }

  if(status !== null){
    if (status){
      container.classList.remove('fail')
      container.classList.add('temp')
      setTimeout(()=>{
        container.classList.remove('temp')
      }, 600)
      container.classList.add('success');
      statusText.textContent = 'Complete!';
    }else{
      // container.classList.remove('success');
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


document.getElementById('url-input').addEventListener('change', (e) => {
    const inputElement = e.target;
    const url = inputElement.value.trim();
    if (!url) return

    const mediaInfo = parseYouTubeUrl(url);
    
    if (!mediaInfo) {
      const t = document.getElementById('iframe-placeholder-text')
      t.innerText = 'Invalid URL'
      setTimeout(() => {
        t.innerText = currentVideoId ? '' : 'No Video'
      }, 5000);
      return;
    }
    
    const {embedUrl, targetVideoId} = get_embeded_url(mediaInfo)
    updateIframe(embedUrl)
    currentVideoId = targetVideoId; 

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
    const urlInput = document.getElementById('url-input');
    if (!urlInput) return;

    const url = urlInput.value.trim();
    if (!url) return;

    const mediaInfo = parseYouTubeUrl(url);
    
    if (!mediaInfo) {
      document.getElementById('iframe-placeholder-text').innerText = 'Invalid URL'
      return;
    }
    
    const {embedUrl, targetVideoId} = get_embeded_url(mediaInfo)
    updateIframe(embedUrl)
    currentVideoId = targetVideoId; 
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
    const res = await fetch('/api/process', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ 
        'url': url, 
        'format_type': format,
        'media_type': selectedType
      })
    });
    
    const data = await res.json();
    const user_id = data['user_id']
    const filename = data['title']
    const size = data['size']
    // setTimeout(()=>{
    //   loading({status:false})
    // }, 200)
    
  }catch(e){
    // console.log('error')
    console.error("Server is not responding")

    setTimeout(()=>{
      console.log('timeout')
      loading({status:false})
      disableControllers(false)
    }, 2000)

  }
  

  document.getElementById('download-btn').onclick = async () => {

    const fileres = await fetch('/api/download', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ 
        'user_id': user_id, 
        'format_type': format,
        'media_type': selectedType })
    });
    
    if (!fileres.ok) throw new Error('Failed to fetch the file from server.');


    const blob = await fileres.blob();
    const downloadUrl = window.URL.createObjectURL(blob);

    const download_element = document.createElement('a');
    download_element.href = downloadUrl;
    download_element.download = filename;
    document.body.appendChild(download_element);
    download_element.click();

    document.body.removeChild(download_element);
    window.URL.revokeObjectURL(downloadUrl);
  };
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