// Filtro de categorías (Todos / Hombre / Mujer)
const buttons = document.querySelectorAll('.filter-btn');
const API_URL = ["localhost", "127.0.0.1", ""].includes(location.hostname)
  ? "http://127.0.0.1:8000"
  : "https://milangel-shop.onrender.com";
let filtroActual = 'todos';

function applyFilter(f){
  filtroActual = f;
  const cards = document.querySelectorAll('.card'); // se busca cada vez, ya existen
  buttons.forEach(b=>b.classList.toggle('active', b.dataset.filter===f));
  cards.forEach(c=>{
    const show = f==='todos' || c.dataset.category===f;
    c.classList.toggle('hidden', !show);
  });
}

buttons.forEach(btn=>{
  btn.addEventListener('click',()=> applyFilter(btn.dataset.filter));
});

// Menú móvil 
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

// no se puede nombres con simbolos para no romper el html
function escapeHtml(texto) {
  return String(texto ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}



function formatearPrecio(precio) {
  if (precio === null || precio === undefined) return "Consultar precio";
  return precio.toLocaleString("es-CO", {
    style: "currency",
    currency: "COP",
    maximumFractionDigits: 0,
  });
}

function crearTarjeta(p) {
  const categoria = p.categoria === "mujer" ? "Mujer" : "Hombre";
  const mensaje = encodeURIComponent(`Hola! Me interesa el ${p.nombre}`);
  return `
    <div class="card" data-category="${escapeHtml(p.categoria)}">
      <div class="card-photo"><img src="${escapeHtml(p.foto_url)}" alt="${escapeHtml(p.marca + " " + p.nombre)}" loading="lazy"></div>
      <div class="card-label">
        <p class="card-tag">${escapeHtml(p.marca)} · ${categoria}</p>
        <h3>${escapeHtml(p.nombre)}</h3>
        <div class="card-meta">
          <span class="card-price">${formatearPrecio(p.precio)}</span>
          <a class="card-wa" href="https://wa.me/573005490316?text=${mensaje}" target="_blank" rel="noopener">Consultar →</a>
        </div>
      </div>
    </div>`;
}

async function cargarProductos() {
  const grid = document.getElementById("grid");
  try {
    const respuesta = await fetch(`${API_URL}/productos`);
    if (!respuesta.ok) throw new Error("Error " + respuesta.status);
    const productos = await respuesta.json();
    grid.innerHTML = productos.map(crearTarjeta).join("");
    applyFilter(filtroActual);
  } catch (error) {
    grid.innerHTML = "<p>No pudimos cargar los zapatos. Escríbenos por WhatsApp.</p>";
    console.error(error);
  }
}

cargarProductos();