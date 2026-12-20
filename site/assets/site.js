(function(){
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // header state
  var hd = document.getElementById('hd');
  if (hd) {
    var overHero = hd.hasAttribute('data-over');
    var onScroll = function(){
      var solid = !overHero || scrollY > 120;
      hd.classList.toggle('solid', solid);
      hd.classList.toggle('over', !solid);
    };
    addEventListener('scroll', onScroll, {passive:true}); onScroll();
  }

  // mobile drawer
  var drawer = document.getElementById('drawer');
  document.querySelectorAll('[data-menu]').forEach(function(b){
    b.addEventListener('click', function(){
      var open = !drawer.classList.contains('open');
      drawer.classList.toggle('open', open);
      document.body.style.overflow = open ? 'hidden' : '';
      if (open) drawer.querySelector('.close').focus();
    });
  });
  if (drawer) drawer.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){drawer.classList.remove('open');document.body.style.overflow=''})});

  // reveal
  var els = document.querySelectorAll('.rv,.ri');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -3% 0px'});
    els.forEach(function(el){io.observe(el)});
  } else els.forEach(function(el){el.classList.add('in')});

  // home stage: picker swaps the hero; slow autoplay unless reduced motion
  var stage = document.querySelector('.stage');
  if (stage) {
    var imgs = stage.querySelectorAll('.slides img'), links = stage.querySelectorAll('.picker a'), cur = [].indexOf.call(imgs, stage.querySelector('.slides img.on')), timer;
    var show = function(i){
      imgs[cur].classList.remove('on'); links[cur].classList.remove('on');
      cur = i; imgs[cur].classList.add('on');
      void links[cur].offsetWidth; links[cur].classList.add('on');
    };
    var play = function(){ if (reduce) return; clearInterval(timer); timer = setInterval(function(){ show((cur + 1) % imgs.length) }, 6500); };
    links.forEach(function(a, i){
      a.addEventListener('mouseenter', function(){ clearInterval(timer); if (i !== cur) show(i) });
      a.addEventListener('focus', function(){ clearInterval(timer); if (i !== cur) show(i) });
      a.addEventListener('mouseleave', play);
    });
    play();
  }

  // room switcher on collection pages (defaults to 'all' so Living, Dining & Bedroom are all visible)
  var tabs = document.querySelectorAll('.room-tab');
  var panels = document.querySelectorAll('.room-panel');
  var pkgPanels = document.querySelectorAll('.pkg-panel');
  var activeRoom = 'all';
  var setRoom = function(room){
    activeRoom = room;
    tabs.forEach(function(t){
      var on = t.dataset.room === room;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    panels.forEach(function(p){ p.hidden = room !== 'all' && p.dataset.room !== room; });
    pkgPanels.forEach(function(p){ p.hidden = room !== 'all' && p.dataset.room !== room; });
  };
  if (tabs.length) {
    tabs.forEach(function(t){ t.addEventListener('click', function(){ setRoom(t.dataset.room); }); });
    var h = location.hash.replace('#','');
    if (h === 'all' || h === 'living' || h === 'dining' || h === 'bedroom') setRoom(h);
  }

  // lightbox for pieces (scoped to active room if filtered)
  var lb = document.getElementById('lb');
  if (lb) {
    var activeCards = function(){
      if (!tabs.length || activeRoom === 'all') return [].slice.call(document.querySelectorAll('.pc'));
      var p = document.querySelector('.room-panel[data-room="' + activeRoom + '"]');
      return p ? [].slice.call(p.querySelectorAll('.pc')) : [];
    };
    var cards = [], at = 0, curViews = [], curView = 0;
    var vtabs = lb.querySelectorAll('.vtab');
    var showView = function(vi){
      curView = vi;
      var pic = lb.querySelector('.pic img');
      var src = curViews[vi] || curViews[0] || '';
      if (src) { pic.src = src; pic.style.display = ''; }
      else { pic.removeAttribute('src'); pic.style.display = 'none'; }
      vtabs.forEach(function(b, idx){
        b.setAttribute('aria-pressed', idx === vi ? 'true' : 'false');
        b.hidden = !curViews[idx];
      });
    };
    vtabs.forEach(function(b, idx){ b.addEventListener('click', function(){ showView(idx); }); });
    var fill = function(i){
      if (!cards.length) return;
      at = (i + cards.length) % cards.length;
      var d = cards[at].dataset;
      curViews = [d.img || '', d.v2 || '', d.dt || ''];
      var pic = lb.querySelector('.pic img');
      pic.alt = d.alt || '';
      showView(0);
      lb.querySelector('.code').textContent = d.code;
      lb.querySelector('h2').textContent = d.name;
      lb.querySelector('[data-k=dim]').textContent = d.dim + ' cm';
      lb.querySelector('[data-k=mat]').textContent = d.mat;
      lb.querySelector('[data-k=qty]').textContent = d.qty;
    };
    document.querySelectorAll('.pc').forEach(function(c){
      c.addEventListener('click', function(){
        cards = activeCards();
        var idx = cards.indexOf(c);
        fill(idx >= 0 ? idx : 0);
        lb.showModal();
      });
    });
    lb.querySelector('.x').addEventListener('click', function(){ lb.close() });
    lb.querySelector('[data-prev]').addEventListener('click', function(){ fill(at - 1) });
    lb.querySelector('[data-next]').addEventListener('click', function(){ fill(at + 1) });
    lb.addEventListener('keydown', function(e){ if (e.key === 'ArrowLeft') fill(at - 1); if (e.key === 'ArrowRight') fill(at + 1); });
    lb.addEventListener('click', function(e){ if (e.target === lb) lb.close() });
  }

  // ambient hero & room videos: play only when visible, respect reduced motion
  var vids = document.querySelectorAll('video[autoplay]');
  if (vids.length) {
    if (reduce) {
      vids.forEach(function(v){ v.removeAttribute('autoplay'); v.pause(); });
    } else if ('IntersectionObserver' in window) {
      var vio = new IntersectionObserver(function(es){
        es.forEach(function(e){
          if (e.isIntersecting) e.target.play().catch(function(){});
          else e.target.pause();
        });
      }, {threshold: 0.15});
      vids.forEach(function(v){ vio.observe(v); });
    }
  }

})();
