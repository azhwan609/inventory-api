// Restores original bank identification (name + real logo) from the original
// bank-transfer.html (commit 68b4cab), served at /static/assets/bank-logos-source.html.
(function(){
  var EXTRA=[
    {name:'بانک ملت',bins:['610433'],color:'#ba0c2f',mark:'م'},
    {name:'بانک کشاورزی',bins:['603770'],color:'#15803d',mark:'ک'},
    {name:'بانک ملی ایران',bins:['603799'],color:'#b91c1c',mark:'م'},
    {name:'بانک تجارت',bins:['627353'],color:'#0f766e',mark:'ت'},
    {name:'بانک صادرات ایران',bins:['603769'],color:'#1d4ed8',mark:'ص'},
    {name:'بانک سپه',bins:['589210'],color:'#334155',mark:'س'},
    {name:'بانک پارسیان',bins:['622106'],color:'#7c3aed',mark:'پ'},
    {name:'بانک پاسارگاد',bins:['502229'],color:'#a16207',mark:'پ'},
    {name:'بانک سامان',bins:['621986'],color:'#0369a1',mark:'س'},
    {name:'بانک رفاه کارگران',bins:['589463'],color:'#be185d',mark:'ر'},
    {name:'بانک سینا',bins:['639346'],color:'#0e7490',mark:'س'},
    {name:'بانک سرمایه',bins:['639607'],color:'#4d7c0f',mark:'س'},
    {name:'بانک شهر',bins:['504706'],color:'#c2410c',mark:'ش'},
    {name:'پست بانک ایران',bins:['627760'],color:'#15803d',mark:'پ'}
  ];
  var BANKS=EXTRA.slice();
  function toLatin(s){return String(s||'').replace(/[۰-۹]/g,function(d){return '۰۱۲۳۴۵۶۷۸۹'.indexOf(d);}).replace(/[٠-٩]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'.indexOf(d);});}
  function findBank(digits){var bin=digits.slice(0,6);for(var i=0;i<BANKS.length;i++){if(BANKS[i].bins&&BANKS[i].bins.indexOf(bin)>-1)return BANKS[i];}return null;}
  function findIn(list,e){for(var i=0;i<list.length;i++){if(list[i].bins&&e.bins&&list[i].bins[0]===e.bins[0])return true;}return false;}
  function logoHTML(bank){
    if(bank.logo) return '<img src="'+bank.logo+'" alt="'+bank.name+'" style="width:100%;height:100%;object-fit:contain;display:block">';
    var c=bank.color||'#555', t=(bank.mark||bank.name.replace('بانک ','').charAt(0)||'?');
    return '<span style="width:100%;height:100%;border-radius:8px;background:'+c+';color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:15px">'+t+'</span>';
  }
  function apply(){
    var input=document.getElementById('cardInput'); if(!input) return;
    var digits=toLatin(input.value).replace(/\D/g,'').slice(0,16);
    if(digits.length<6) return;
    var bank=findBank(digits);
    var chip=document.getElementById('bankChip'), nameEl=document.getElementById('bankName'), logoEl=document.getElementById('bankLogo');
    if(chip&&nameEl&&logoEl){chip.hidden=false; nameEl.textContent=bank?bank.name:'بانک نامشخص'; logoEl.innerHTML=bank?logoHTML(bank):'<span style="font-weight:900">?</span>'; logoEl.style.background=bank&&bank.logo?'#fff':'transparent';}
    if(bank){localStorage.setItem('transferBank',bank.name); var dest=document.getElementById('destBank'); if(dest) dest.textContent=bank.name; var rec=document.getElementById('r-bank'), rc=document.getElementById('receipt'); if(rec&&rc&&rc.classList.contains('active')) rec.textContent=bank.name;}
  }
  fetch('/static/assets/bank-logos-source.html').then(function(r){return r.text();}).then(function(t){var m=t.match(/const BANKS\s*=\s*(\[[\s\S]*?\]);/); if(m){try{var orig=JSON.parse(m[1]); if(Array.isArray(orig)&&orig.length) BANKS=orig.concat(EXTRA.filter(function(e){return !findIn(orig,e);}));}catch(e){console.error('banks parse',e);}} apply();}).catch(function(e){console.error('banks load',e);});
  document.addEventListener('input',function(ev){if(ev.target&&ev.target.id==='cardInput') setTimeout(apply,0);},true);
  document.addEventListener('click',function(){setTimeout(apply,50);},true);
  setInterval(apply,600);
})();
