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

function previews() {
  const pool = VARIANTS.filter(hasPhoto);
  // Spread the initial selection across the collection and keep ties stable.
  pool.sort((a,b) => score(b)-score(a) || (a.no*37%89)-(b.no*37%89));
  document.querySelector('.stage').replaceChildren(...pool.slice(0,12).map(v => product(v,true)));
}

function quiz() {
  const [title,choices,hint] = questions[step];
  main.className = 'quiz';
  main.innerHTML = `
    <div class="stage" aria-label="Pilihan parfum"></div>
    <section>
      <div class="row"><button id="back" aria-label="Kembali" ${step ? '' : 'disabled'}>←</button>
      <div><small>PERTANYAAN 0${step+1} / 03</small><h1 tabindex="-1">${title}</h1></div>
      <button id="next" aria-label="${step===2?'Lihat hasil':'Lanjut'}">→</button></div>
      <div class="choices">${choices.map(label=>'<button>'+label+'</button>').join('')}</div>
      <div class="foot"><details><summary>Info aroma</summary>${hint}</details><button id="skip">Lewati</button></div>
    </section>`;
  const buttons = [...main.querySelectorAll('.choices button')];
  function update() {
    buttons.forEach((button,i)=>button.setAttribute('aria-pressed',answers[step]===i));
    main.querySelector('#next').disabled = answers[step] === null;
    previews();
  }
  buttons.forEach((button,i)=>button.onclick=()=>{ answers[step]=i; update(); });
  function advance() {
    if (step===2) location.hash='hasil';
    else { step++; quiz(); }
  }
  main.querySelector('#back').onclick=()=>{ step--; quiz(); };
  main.querySelector('#skip').onclick=()=>{ answers[step]=null; advance(); };
  main.querySelector('#next').onclick=advance;
  update();
  main.querySelector('h1').focus({preventScroll:true});
}

function route() {
  window.scrollTo(0,0);
  const page = location.hash.slice(1);
  if (!['collection','hasil','about','contact'].includes(page)) return quiz();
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
    list([...VARIANTS].sort((a,b)=>score(b)-score(a)).slice(0,3));
  } else {
    const input=main.querySelector('input');
    input.oninput=()=>list(VARIANTS.filter(v=>[v.name,...v.top,...v.mid,...v.base].join(' ').toLowerCase().includes(input.value.trim().toLowerCase())));
    list(VARIANTS);
  }
}
window.addEventListener('hashchange',route);
route();
