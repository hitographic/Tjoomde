const main = document.querySelector('main');
const questions = [
  ['Aroma apa yang kamu suka?', ['Segar','Floral','Hangat'], 'Kategori aroma mengikuti pengelompokan koleksi Tjoomde.'],
  ['Nuansa mana yang kamu pilih?', ['Buah','Rempah','Bunga'], 'Kami mencari nuansa ini dari aroma pembuka hingga aroma akhir.'],
  ['Aroma akhir favoritmu?', ['Musk','Vanila','Kayu'], 'Aroma akhir adalah wangi yang tertinggal setelah parfum mengering.']
];
const accents = [/apple|pear|berry|fruit|peach|mango|orange|lemon|pineapple|lychee|plum|mandarin|cherry|grape|melon/i,
  /pepper|cardamom|cinnamon|saffron|ginger|nutmeg|clove|spic/i,
  /rose|floral|blossom|jasmine|violet|iris|orchid|lavender|lily|ylang/i];
const bases = [/musk/i,/vanilla|vanilin/i,/wood|cedar|oud|vetiver|sandal/i];
let answers = [null,null,null];
let step = 0;

function score(v) {
  const [family, accent, base] = answers;
  return Number(v.cat === ['fresh','floral','warm'][family])*4
    + Number([ ...v.top, ...v.mid, ...v.base ].some(note => accents[accent]?.test(note)))*2
    + Number(v.base.some(note => bases[base]?.test(note)));
}

function hasPhoto(v) {
  return v.no <= 30 || v.no === 38 || (v.no >= 45 && v.no <= 84);
}

function product(v, preview=false) {
  const link = document.createElement('a');
  link.href = v.dir + '/';
  link.innerHTML = '<div class="photo"><img alt=""></div><strong></strong>';
  const img = link.querySelector('img');
  img.loading = preview ? 'eager' : 'lazy';
  img.onerror = () => { img.parentElement.textContent = v.name.slice(0,1); };
  if (hasPhoto(v)) img.src = 'assets/thumbs/' + v.dir + '.jpg';
  else img.onerror();
  link.querySelector('strong').textContent = v.name;
  if (preview) return link;
  const article = document.createElement('article');
  const notes = document.createElement('small');
  notes.textContent = [v.top[0],v.mid[0],v.base[0]].filter(Boolean).join(' · ');
  const price = document.createElement('p');
  price.textContent = (v.price30 === '—' ? 'Tanya harga' : v.price30) + ' / 30 ml';
  const buy = document.createElement('a');
  buy.className = 'buy';
  buy.textContent = 'Checkout WhatsApp ↗';
  buy.href = 'https://wa.me/6281384812214?text=' + encodeURIComponent(
    'Halo Tjoomde! Saya ingin pesan ' + v.name + ' Extrait de Parfum 30 ml. Apakah masih tersedia?');
  buy.target = '_blank';
  buy.rel = 'noopener';
  article.append(link,notes,price,buy);
  return article;
}

// Use the same tie-breaks in the live preview and on the results page.
function rankedProducts() {
  return [...VARIANTS].sort((a,b) => score(b)-score(a)
    || Number(hasPhoto(b))-Number(hasPhoto(a))
    || (a.no*37%89)-(b.no*37%89));
}

// The short side holds a complete circle. Fill the remaining space with
// symmetric sections of larger circles without clipping any product links.
function positions(width, height) {
  const size = Math.min(width, height);
  const long = Math.max(width, height);
  const points = [];
  function add(x, y, diameter) {
    points.push({x, y, diameter});
  }
  const hero = size * .227;
  add(-size*.164, -size*.132, hero);
  add( size*.164, -size*.132, hero);
  add(0, size*.157, hero);
  for (let i=0; i<12; i++) {
    const angle = i * Math.PI / 6;
    add(Math.cos(angle)*size*.43, Math.sin(angle)*size*.43, size*.112);
  }
  const rings = long/size > 1.88 ? 2 : long/size > 1.28 ? 1 : 0;
  for (let ring=1; ring<=rings; ring++) {
    const diameter = size * (ring===1 ? .09 : .065);
    const radius = size*.43 + (long*.46 - size*.43)*ring/rings;
    const arc = Math.asin((size*.48 - diameter/2)/radius);
    const count = ring===1 ? 6 : 5;
    for (let i=0; i<count; i++) {
      const angle = arc * (2*i/(count-1) - 1);
      const x = Math.cos(angle)*radius;
      const y = Math.sin(angle)*radius;
      for (const side of [-1,1]) {
        if (width >= height) add(side*x, y, diameter);
        else add(y, side*x, diameter);
      }
    }
  }
  return points;
}

let observer;
function previews() {
  const stage = main.querySelector('.stage');
  if (!stage.clientWidth || !stage.clientHeight) return;
  const slots = positions(stage.clientWidth, stage.clientHeight);
  const ranked = rankedProducts();
  const items = ranked.slice(0,3).concat(ranked.slice(3).filter(hasPhoto));
  // Keep the same nodes so a perfume can move from the rim to the centre.
  const previous = new Map([...stage.children].map(el=>[el.dataset.id, el]));
  slots.forEach(({x,y,diameter},i)=>{
    const v = items[i];
    const id = String(v.no);
    const link = previous.get(id) || product(v,true);
    previous.delete(id);
    link.dataset.id = id;
    link.title = v.name;
    link.classList.toggle('primary',i<3);
    link.style.transform = `translate(${x}px,${y}px)`;
    link.style.setProperty('--diameter',diameter+'px');
    const next = stage.children[i] || null;
    if (link === next) return;
    if (link.isConnected && stage.moveBefore) stage.moveBefore(link,next);
    else stage.insertBefore(link,next);
  });
  for (const link of previous.values()) link.remove();
}

function quiz() {
  const [title,choices,hint] = questions[step];
  if (!main.classList.contains('quiz')) {
    main.className = 'quiz';
    main.innerHTML = `
      <div class="stage" role="group" aria-label="Pilihan parfum"></div>
      <section aria-labelledby="question"></section>`;
    observer = new ResizeObserver(previews);
    observer.observe(main.querySelector('.stage'));
  }
  const card = main.querySelector('section');
  card.innerHTML = `
    <div class="row">
      <button id="back" aria-label="Kembali" ${step ? '' : 'disabled'}></button>
      <h1 id="question" tabindex="-1">${title}</h1>
      <details><summary aria-label="Info aroma">i</summary><p>${hint}</p></details>
      <button id="next" aria-label="${step===2?'Lihat hasil':'Lanjut'}"></button>
    </div>
    <input type="range" min="0" max="100" step="1" aria-labelledby="question">
    <div class="choices">${choices.map(label=>'<button>'+label+'</button>').join('')}</div>
    <div class="foot">
      <small>PERTANYAAN 0${step+1} / 03</small>
      <button id="skip">Lewati</button>
    </div>`;
  const slider = card.querySelector('input');
  const buttons = [...card.querySelectorAll('.choices button')];
  function update() {
    const answer = answers[step];
    slider.setAttribute('aria-valuetext',choices[answer] ?? 'Belum dipilih');
    buttons.forEach((button,i)=>button.setAttribute('aria-pressed',answer===i));
    card.querySelector('#next').disabled = answer === null;
    previews();
  }
  function select(i) {
    if (answers[step] === i) return;
    answers[step] = i;
    update();
  }
  function snap(i) {
    slider.value = 50*i;
    select(i);
  }
  slider.value = (answers[step] ?? 1)*50;
  buttons.forEach((button,i)=>button.onclick=()=>snap(i));
  slider.oninput = ()=>select(Math.round(slider.valueAsNumber/50));
  // Tapping the default middle stop does not fire an input event.
  const commit = ()=>snap(Math.round(slider.valueAsNumber/50));
  slider.onchange = slider.onclick = commit;
  slider.addEventListener('touchend', commit, {passive:true});
  slider.onkeydown = event=>{
    const deltas = {ArrowLeft:-1, ArrowDown:-1, ArrowRight:1, ArrowUp:1, Enter:0, ' ':0};
    if (Object.hasOwn(deltas,event.key)) {
      event.preventDefault();
      snap(Math.max(0,Math.min(2,Math.round(slider.valueAsNumber/50)+deltas[event.key])));
    }
  };
  function advance() {
    if (step===2) location.hash='hasil';
    else { step++; quiz(); }
  }
  card.querySelector('#back').onclick=()=>{ step--; quiz(); };
  card.querySelector('#skip').onclick=()=>{ answers[step]=null; advance(); };
  card.querySelector('#next').onclick=advance;
  update();
  card.querySelector('h1').focus({preventScroll:true});
}

function route() {
  window.scrollTo(0,0);
  const page = location.hash.slice(1);
  if (!['collection','hasil','about','contact'].includes(page)) return quiz();
  observer?.disconnect();
  main.className = 'catalog';
  main.innerHTML = '<a href="#">← Cari parfum</a>';
  if(page==='about'||page==='contact'){
    main.innerHTML += '<h1>Tjoomde</h1><p>Jelajahi koleksi Extrait de Parfum 30 ml kami.</p><a href="#collection">Lihat koleksi</a> · <a href="https://wa.me/6281384812214">Hubungi via WhatsApp ↗</a>';
    return;
  }
  const result = page==='hasil' && answers.some(a=>a!==null);
  main.innerHTML += result ? '<h1>Pilihan untukmu</h1><p></p><button>Mulai lagi ↻</button>'
    : '<h1>Koleksi parfum</h1><input type="search" aria-label="Cari nama atau aroma" placeholder="Cari nama atau aroma…">';
  const grid = document.createElement('div');
  grid.className='grid';
  main.append(grid);
  function list(items){
    grid.replaceChildren(...items.map(v=>product(v)));
    if(!items.length) grid.textContent='Parfum tidak ditemukan.';
  }
  if(result){
    main.querySelector('p').textContent=answers.map((a,i)=>questions[i][1][a]).filter(Boolean).join(' · ');
    main.querySelector('button').onclick=()=>{ answers.fill(null); step=0; location.hash=''; };
    list(rankedProducts().slice(0,3));
  } else {
    const input=main.querySelector('input');
    input.oninput=()=>list(VARIANTS.filter(v=>[v.name,...v.top,...v.mid,...v.base].join(' ').toLowerCase().includes(input.value.trim().toLowerCase())));
    list(VARIANTS);
  }
}
window.addEventListener('hashchange',route);
route();
