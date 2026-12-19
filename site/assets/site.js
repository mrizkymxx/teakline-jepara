(function(){
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // header state
  var hd = document.getElementById('hd');
  if (hd) {
    var overHero = hd.hasAttribute('data-over');
    var onScroll = function(){
      var solid = !overHero || scrollY > innerHeight * 0.8 - 84;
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
    var io = new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -10% 0px'});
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

  // lightbox for pieces
  var lb = document.getElementById('lb');
  if (lb) {
    var cards = [].slice.call(document.querySelectorAll('.pc')), at = 0;
    var fill = function(i){
      at = (i + cards.length) % cards.length;
      var d = cards[at].dataset;
      lb.querySelector('.pic img').src = d.img;
      lb.querySelector('.pic img').alt = d.alt;
      lb.querySelector('.code').textContent = d.code;
      lb.querySelector('h2').textContent = d.name;
      lb.querySelector('[data-k=dim]').textContent = d.dim + ' cm';
      lb.querySelector('[data-k=mat]').textContent = d.mat;
      lb.querySelector('[data-k=qty]').textContent = d.qty;
    };
    cards.forEach(function(c, i){ c.addEventListener('click', function(){ fill(i); lb.showModal(); }) });
    lb.querySelector('.x').addEventListener('click', function(){ lb.close() });
    lb.querySelector('[data-prev]').addEventListener('click', function(){ fill(at - 1) });
    lb.querySelector('[data-next]').addEventListener('click', function(){ fill(at + 1) });
    lb.addEventListener('keydown', function(e){ if (e.key === 'ArrowLeft') fill(at - 1); if (e.key === 'ArrowRight') fill(at + 1); });
    lb.addEventListener('click', function(e){ if (e.target === lb) lb.close() });
  }

  // enquiry form
  var form = document.getElementById('quote');
  if (form) {
    var status = document.getElementById('status'), TO = 'muhamrizky00@gmail.com';
    var pre = new URLSearchParams(location.search).get('c');
    if (pre) pre.split(',').forEach(function(v){ var c = form.querySelector('input[value="' + v + '"]'); if (c) c.checked = true; });
    form.addEventListener('submit', function(e){
      e.preventDefault();
      status.className = 'status'; status.textContent = '';
      var bad = [].slice.call(form.querySelectorAll('[required]')).filter(function(el){ return !el.value.trim() || (el.type === 'email' && !/^\S+@\S+\.\S+$/.test(el.value)) });
      if (bad.length) { status.className = 'status err'; status.textContent = 'Please add your name and a valid email.'; bad[0].focus(); return; }
      if (form._honey.value) return;
      var data = {}; new FormData(form).forEach(function(v, k){ if (k === '_honey') return; data[k] = data[k] ? data[k] + ', ' + v : v });
      if (!data.message) data.message = '(no message)';
      var btn = form.querySelector('button'), label = btn.textContent; btn.disabled = true; btn.textContent = 'Sending';
      fetch('/api/quote', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)})
        .then(function(r){ return r.json().then(function(j){ if (!r.ok || !j.ok) throw new Error(j.error || r.status) }) })
        .then(function(){ form.reset(); status.className = 'status ok'; status.textContent = 'Thank you. Your request has arrived. Expect a reply within two working days.' })
        .catch(function(){
          var body = Object.keys(data).map(function(k){ return k + ': ' + data[k] }).join('\n');
          status.className = 'status err';
          status.innerHTML = 'The form could not send. <a href="mailto:' + TO + '?subject=' + encodeURIComponent('Teakline project enquiry') + '&body=' + encodeURIComponent(body) + '">Send it by email instead</a>.';
        })
        .then(function(){ btn.disabled = false; btn.textContent = label });
    });
  }
})();
