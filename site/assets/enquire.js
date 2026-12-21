(function(){
  var form = document.getElementById('brief');
  if (!form) return;
  var DATA = JSON.parse(document.getElementById('brief-data').textContent);
  var EMAIL = 'atelier@teakline.site';
  var esc = function(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c] }) };
  var uid = 0;

  // Select with suggestions: pick an option or type your own wording.
  form.querySelectorAll('.cb').forEach(function(root){
    var input = root.querySelector('input'), toggle = root.querySelector('.cb-t');
    var list = document.createElement('ul'), id = 'cb' + (++uid), opts = DATA[root.dataset.src] || [], items = [], act = -1, typed = false;
    list.className = 'cb-list'; list.id = id; list.setAttribute('role', 'listbox'); root.appendChild(list);
    input.setAttribute('role', 'combobox'); input.setAttribute('aria-autocomplete', 'list');
    input.setAttribute('aria-expanded', 'false'); input.setAttribute('aria-controls', id);
    function render(){
      var q = input.value.trim(), ql = q.toLowerCase();
      items = opts.filter(function(o){ return !typed || o.v.toLowerCase().indexOf(ql) > -1 });
      if (typed && q && !opts.some(function(o){ return o.v.toLowerCase() === ql })) items.push({v:q, own:true});
      list.innerHTML = items.map(function(o, i){
        return '<li role="option" id="' + id + '-' + i + '" data-i="' + i + '"' + (o.own ? ' class="own"' : '') + ' aria-selected="' + (o.v === input.value) + '">' + (o.own ? 'Use “<b>' + esc(o.v) + '</b>”' : esc(o.v)) + '</li>';
      }).join('');
      root.classList.toggle('open', items.length > 0); act = -1;
    }
    function open(){ render(); input.setAttribute('aria-expanded', String(items.length > 0)) }
    function close(){ root.classList.remove('open'); input.setAttribute('aria-expanded', 'false'); input.removeAttribute('aria-activedescendant'); typed = false }
    function pick(i){ if (items[i]){ input.value = items[i].v; close() } }
    function move(d){
      if (!root.classList.contains('open')) open();
      if (!items.length) return;
      act = (act + d + items.length) % items.length;
      [].forEach.call(list.children, function(li, i){ li.classList.toggle('act', i === act) });
      var li = list.children[act]; input.setAttribute('aria-activedescendant', li.id);
      if (li.offsetTop < list.scrollTop) list.scrollTop = li.offsetTop;
      else if (li.offsetTop + li.offsetHeight > list.scrollTop + list.clientHeight) list.scrollTop = li.offsetTop + li.offsetHeight - list.clientHeight;
    }
    input.addEventListener('focus', open);
    input.addEventListener('click', function(){ if (!root.classList.contains('open')) open() });
    input.addEventListener('input', function(){ typed = true; open() });
    input.addEventListener('blur', function(){ setTimeout(close, 120) });
    input.addEventListener('keydown', function(e){
      if (e.key === 'ArrowDown'){ e.preventDefault(); move(1) }
      else if (e.key === 'ArrowUp'){ e.preventDefault(); move(-1) }
      else if (e.key === 'Enter'){ e.preventDefault(); if (act > -1) pick(act); else close() }
      else if (e.key === 'Escape'){ close() }
    });
    list.addEventListener('mousedown', function(e){ var li = e.target.closest('li[data-i]'); if (li){ e.preventDefault(); pick(+li.dataset.i) } });
    toggle.addEventListener('mousedown', function(e){ e.preventDefault(); if (root.classList.contains('open')) close(); else { input.focus(); open() } });
  });

  // Preselect collections from ?c=Name and package from ?pkg=
  var qs = new URLSearchParams(location.search);
  var pre = qs.get('c');
  if (pre) pre.split(',').forEach(function(v){ var c = form.querySelector('input[name=collections][value="' + v.trim() + '"]'); if (c) c.checked = true });
  var pkg = qs.get('pkg'), msgEl = document.getElementById('f-message');
  if (pkg && msgEl && !msgEl.value) msgEl.value = 'Package: ' + pkg + '\nPreferred collection (Sura / Karta / Nusa): \nTarget timeline / destination port: ';

  // Attachments
  var files = [], picker = document.getElementById('files'), fl = document.getElementById('file-list');
  var size = function(b){ return b > 1048576 ? (b / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(b / 1024)) + ' KB' };
  function renderFiles(notes){
    fl.innerHTML = files.map(function(f, i){ return '<li><span>' + esc(f.name) + '</span><small>' + size(f.size) + '</small><button type="button" data-i="' + i + '" aria-label="Remove ' + esc(f.name) + '">&times;</button></li>' }).join('')
      + (notes || []).map(function(n){ return '<li class="err">' + esc(n) + '</li>' }).join('');
  }
  picker.addEventListener('change', function(){
    var notes = [];
    [].forEach.call(picker.files, function(f){
      if (files.length >= 6) notes.push(f.name + ': limit of 6 files');
      else if (f.size > 20 * 1048576) notes.push(f.name + ': over 20 MB, please share a link in the details');
      else if (!files.some(function(x){ return x.name === f.name && x.size === f.size })) files.push(f);
    });
    picker.value = ''; renderFiles(notes);
  });
  fl.addEventListener('click', function(e){ var b = e.target.closest('button[data-i]'); if (b){ files.splice(+b.dataset.i, 1); renderFiles() } });

  form.addEventListener('keydown', function(e){ if (e.key === 'Enter' && e.target.tagName === 'INPUT') e.preventDefault() });

  // Submit
  var status = document.getElementById('status'), btn = document.getElementById('send');
  function mark(el, msg){
    var f = el.closest('.fld'); f.classList.add('bad');
    if (!f.querySelector('.msg')){ var m = document.createElement('p'); m.className = 'msg'; m.textContent = msg; f.appendChild(m) }
    el.addEventListener('input', function clear(){ f.classList.remove('bad'); var m = f.querySelector('.msg'); if (m) m.remove(); el.removeEventListener('input', clear) });
  }
  form.addEventListener('submit', function(e){
    e.preventDefault();
    status.className = 'status'; status.textContent = '';
    var v = function(n){ return (form.elements[n].value || '').trim() };
    var d = {name:v('name'), email:v('email'), company:v('company'), location:v('location'), project_type:v('project_type'),
      collections:[].filter.call(form.querySelectorAll('input[name=collections]'), function(c){ return c.checked }).map(function(c){ return c.value }).join(', '),
      message:v('message')};
    var bad = [];
    if (!d.name) bad.push([form.elements.name, 'Please add your name.']);
    if (!/^\S+@\S+\.\S+$/.test(d.email)) bad.push([form.elements.email, 'Please add a valid email.']);
    if (bad.length){ bad.forEach(function(b){ mark(b[0], b[1]) }); bad[0][0].focus(); return }
    if (form.elements._honey.value) return;
    var tsEl = form.querySelector('input[name="cf-turnstile-response"]');
    var tsToken = tsEl ? tsEl.value.trim() : '';
    if (!tsToken){ status.className = 'status err'; status.textContent = 'Please complete the verification check above before sending.'; return }
    var fd = new FormData();
    Object.keys(d).forEach(function(k){ if (d[k]) fd.append(k, d[k]) });
    fd.append('cf-turnstile-response', tsToken);
    files.forEach(function(f){ fd.append('files', f, f.name) });
    var label = btn.textContent; btn.disabled = true; btn.textContent = 'Sending';
    fetch('/api/quote', {method:'POST', body:fd})
      .then(function(r){ return r.json().then(function(j){ if (!r.ok || !j.ok) throw new Error(j.error || r.status) }) })
      .then(function(){ form.reset(); files = []; renderFiles(); if (window.turnstile) turnstile.reset(); status.className = 'status ok'; status.textContent = 'Thank you, ' + d.name.split(' ')[0] + '. Your enquiry has arrived. Expect a reply within two working days.' })
      .catch(function(){
        if (window.turnstile) turnstile.reset();
        var body = Object.keys(d).filter(function(k){ return d[k] }).map(function(k){ return k + ': ' + d[k] }).join('\n');
        status.className = 'status err';
        status.innerHTML = 'The form could not send. <a href="mailto:' + EMAIL + '?subject=' + encodeURIComponent('Teakline project enquiry') + '&body=' + encodeURIComponent(body) + '">Send it by email instead</a>.';
      })
      .then(function(){ btn.disabled = false; btn.textContent = label });
  });
})();
