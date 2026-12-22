// Filtro de categorías (Todos / Hombre / Mujer)
const buttons = document.querySelectorAll('.filter-btn');
const API_URL = ["localhost", "127.0.0.1", ""].includes(location.hostname)
  ? "http://127.0.0.1:8000"
  : "https://milangel-shop.onrender.com";
const WHATSAPP = "573005490316";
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
        <span class="card-price">${formatearPrecio(p.precio)}</span>
        <div class="card-meta">
          <button class="card-agregar" type="button" data-accion="agregar" data-id="${p.id}">Agregar</button>
          <a class="card-wa" href="https://wa.me/${WHATSAPP}?text=${mensaje}" target="_blank" rel="noopener">Consultar →</a>
        </div>
      </div>
    </div>`;
}

// ---------- Carrito ----------
// Solo se guarda [{id, cantidad}]. El nombre, la foto y el precio salen siempre de la API.
const CLAVE_CARRITO = "milangel_carrito";
const MAX_CANTIDAD = 10; // por zapato: evita pedidos enormes por error
const carritoBtn = document.getElementById("carritoBtn");
const carritoPanel = document.getElementById("carrito");
const carritoLista = document.getElementById("carritoLista");

let productosPorId = new Map();
let estadoProductos = "cargando"; // "cargando", "listo" o "error"
let carrito = leerCarrito();

function leerCarrito() {
  // El navegador podría tener un dato dañado: solo se aceptan líneas válidas
  try {
    const datos = JSON.parse(localStorage.getItem(CLAVE_CARRITO));
    if (!Array.isArray(datos)) return [];
    const vistos = new Set();
    return datos.filter(l => {
      const valida = l && Number.isInteger(l.id) && Number.isInteger(l.cantidad)
        && l.cantidad >= 1 && l.cantidad <= MAX_CANTIDAD && !vistos.has(l.id);
      if (valida) vistos.add(l.id);
      return valida;
    });
  } catch {
    return [];
  }
}

function guardarCarrito() {
  try {
    localStorage.setItem(CLAVE_CARRITO, JSON.stringify(carrito));
  } catch (error) {
    console.warn("No se pudo guardar el carrito", error); // sigue funcionando hasta cerrar la página
  }
  pintarCarrito();
}

// Devuelve false si ya se llegó al máximo
function agregarAlCarrito(id) {
  const linea = carrito.find(l => l.id === id);
  if (linea && linea.cantidad >= MAX_CANTIDAD) return false;
  if (linea) linea.cantidad++;
  else carrito.push({ id, cantidad: 1 });
  guardarCarrito();
  return true;
}

function cambiarCantidad(id, cantidad) {
  if (cantidad < 1) {
    carrito = carrito.filter(l => l.id !== id);
  } else {
    const linea = carrito.find(l => l.id === id);
    if (linea) linea.cantidad = Math.min(cantidad, MAX_CANTIDAD);
  }
  guardarCarrito();
}

function vaciarCarrito() {
  carrito = [];
  guardarCarrito();
}

// Suma solo si todos los zapatos tienen precio; si falta alguno devuelve null
function totalCarrito() {
  let total = 0;
  for (const { id, cantidad } of carrito) {
    const precio = productosPorId.get(id).precio;
    if (precio === null || precio === undefined) return null;
    total += precio * cantidad;
  }
  return total;
}

function mensajePedido() {
  const lineas = carrito.map(({ id, cantidad }) => {
    const p = productosPorId.get(id);
    const marca = p.marca ? ` (${p.marca})` : "";
    const tienePrecio = p.precio !== null && p.precio !== undefined;
    return `- ${cantidad} x ${p.nombre}${marca} - ${formatearPrecio(tienePrecio ? p.precio * cantidad : null)}`;
  });
  const total = totalCarrito();
  return `Hola! Quiero hacer este pedido:\n${lineas.join("\n")}\n\nTotal: ${total === null ? "por confirmar" : formatearPrecio(total)}`;
}

function crearLinea({ id, cantidad }) {
  const p = productosPorId.get(id);
  const nombre = escapeHtml(p.nombre);
  return `
    <div class="linea">
      <img src="${escapeHtml(p.foto_url)}" alt="">
      <div class="linea-datos">
        <h3>${nombre}</h3>
        <p>${formatearPrecio(p.precio)}</p>
        <div class="linea-cantidad">
          <button type="button" data-accion="restar" data-id="${id}" aria-label="Quitar uno de ${nombre}">−</button>
          <span>${cantidad}</span>
          <button type="button" data-accion="sumar" data-id="${id}" aria-label="Agregar uno de ${nombre}" ${cantidad >= MAX_CANTIDAD ? "disabled" : ""}>+</button>
          <button type="button" class="linea-quitar" data-accion="quitar" data-id="${id}" aria-label="Quitar ${nombre} del carrito">Quitar</button>
        </div>
      </div>
    </div>`;
}

// Única función que dibuja el carrito: contador, lista, total y enlace de WhatsApp
function pintarCarrito() {
  const unidades = carrito.reduce((suma, l) => suma + l.cantidad, 0);
  const contador = document.getElementById("carritoContador");
  contador.textContent = unidades;
  contador.hidden = unidades === 0;

  const mostrar = carrito.length > 0 && estadoProductos === "listo";
  document.getElementById("carritoPie").hidden = !mostrar;
  const confirmar = document.getElementById("carritoConfirmar");

  if (!mostrar) {
    confirmar.removeAttribute("href");
    let aviso = "Tu carrito está vacío.";
    if (carrito.length > 0) {
      aviso = estadoProductos === "cargando"
        ? "Cargando tu carrito…"
        : "No pudimos cargar tu carrito ahora, pero sigue guardado. Recarga la página en un momento.";
    }
    carritoLista.innerHTML = `<p class="carrito-aviso">${aviso}</p>`;
    return;
  }

  carritoLista.innerHTML = carrito.map(crearLinea).join("");
  const total = totalCarrito();
  document.getElementById("carritoTotal").textContent = total === null ? "Por confirmar" : formatearPrecio(total);
  confirmar.href = `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(mensajePedido())}`;
}

function abrirCarrito() {
  closeMenu();
  carritoPanel.classList.add("open");
  scrim.classList.add("open");
  carritoBtn.setAttribute("aria-expanded", "true");
  document.getElementById("carritoCerrar").focus();
}

function cerrarCarrito() {
  if (!carritoPanel.classList.contains("open")) return;
  carritoPanel.classList.remove("open");
  scrim.classList.remove("open");
  carritoBtn.setAttribute("aria-expanded", "false");
  carritoBtn.focus();
}

carritoBtn.addEventListener("click", abrirCarrito);
document.getElementById("carritoCerrar").addEventListener("click", cerrarCarrito);
document.getElementById("carritoVaciar").addEventListener("click", () => {
  vaciarCarrito();
  document.getElementById("carritoCerrar").focus();
});
scrim.addEventListener("click", cerrarCarrito);
document.addEventListener("keydown", e => {
  if (e.key === "Escape") cerrarCarrito();
});

// Un solo listener para todas las tarjetas, aunque se creen después
document.getElementById("grid").addEventListener("click", e => {
  const boton = e.target.closest('[data-accion="agregar"]');
  if (!boton) return;
  const agregado = agregarAlCarrito(Number(boton.dataset.id));
  boton.textContent = agregado ? "Agregado ✓" : `Máximo ${MAX_CANTIDAD}`;
  clearTimeout(boton.temporizador);
  boton.temporizador = setTimeout(() => { boton.textContent = "Agregar"; }, 1200);
});

carritoLista.addEventListener("click", e => {
  const boton = e.target.closest("[data-accion]");
  if (!boton) return;
  const { accion } = boton.dataset;
  const id = Number(boton.dataset.id);
  const linea = carrito.find(l => l.id === id);
  if (!linea) return;
  if (accion === "sumar") cambiarCantidad(id, linea.cantidad + 1);
  if (accion === "restar") cambiarCantidad(id, linea.cantidad - 1);
  if (accion === "quitar") cambiarCantidad(id, 0);
  // Al redibujar se pierde el foco: se devuelve al mismo botón o, si ya no está, al de cerrar
  const mismo = carritoLista.querySelector(`[data-accion="${accion}"][data-id="${id}"]:not(:disabled)`);
  (mismo || document.getElementById("carritoCerrar")).focus();
});

// Si el carrito cambia en otra pestaña, esta se actualiza
window.addEventListener("storage", e => {
  if (e.key !== CLAVE_CARRITO && e.key !== null) return;
  carrito = leerCarrito();
  if (estadoProductos === "listo") carrito = carrito.filter(l => productosPorId.has(l.id));
  pintarCarrito();
});

async function cargarProductos() {
  const grid = document.getElementById("grid");
  // Render duerme la API si no hay visitas: si tarda, se le explica al cliente
  const avisoLento = setTimeout(() => {
    document.getElementById("gridAviso").textContent = "La tienda está despertando. Puede tardar hasta un minuto…";
  }, 4000);
  try {
    const respuesta = await fetch(`${API_URL}/productos`);
    if (!respuesta.ok) throw new Error("Error " + respuesta.status);
    const productos = await respuesta.json();
    grid.innerHTML = productos.map(crearTarjeta).join("");
    applyFilter(filtroActual);
    productosPorId = new Map(productos.map(p => [p.id, p]));
    estadoProductos = "listo";
    // Los zapatos ocultos o eliminados salen del carrito
    carrito = carrito.filter(l => productosPorId.has(l.id));
    guardarCarrito();
  } catch (error) {
    grid.innerHTML = `<p class="grid-aviso">No pudimos cargar los zapatos. Recarga la página o escríbenos por WhatsApp.</p>`;
    console.error(error);
    estadoProductos = "error"; // el carrito guardado no se toca
    pintarCarrito();
  } finally {
    clearTimeout(avisoLento);
  }
}

pintarCarrito();
cargarProductos();