// Filtro de categorías (Todos / Hombre / Mujer)
const buttons = document.querySelectorAll('.filter-btn');
const cards = document.querySelectorAll('.card');

function applyFilter(f){
  buttons.forEach(b=>b.classList.toggle('active', b.dataset.filter===f));
  cards.forEach(c=>{
    const show = f==='todos' || c.dataset.category===f;
    c.classList.toggle('hidden', !show);
  });
}

buttons.forEach(btn=>{
  btn.addEventListener('click',()=> applyFilter(btn.dataset.filter));
});

// Menú móvil (hamburguesa)
const burger = document.getElementById('burger');
const mobileNav = document.getElementById('mobileNav');
const scrim = document.getElementById('scrim');

function openMenu(){
  mobileNav.classList.add('open');
  scrim.classList.add('open');
}
function closeMenu(){
  mobileNav.classList.remove('open');
  scrim.classList.remove('open');
}

burger.addEventListener('click', openMenu);
scrim.addEventListener('click', closeMenu);

document.querySelectorAll('.mobile-nav a[data-filter]').forEach(link=>{
  link.addEventListener('click', ()=>{
    applyFilter(link.dataset.filter);
    closeMenu();
    document.getElementById('catalogo').scrollIntoView({behavior:'smooth'});
  });
});