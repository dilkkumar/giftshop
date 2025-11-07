const API = "/api"; // when deployed with k8s this will resolve via proxy/port-forward; locally you may use http://localhost:30080

async function fetchProducts(){
  const res = await fetch(`${API}/products`);
  const data = await res.json();
  renderProducts(data);
}

function renderProducts(products){
  const container = document.getElementById("products");
  container.innerHTML = "";
  products.forEach(p=>{
    const el = document.createElement("div");
    el.className = "product";
    el.innerHTML = `
      <h3>${p.name}</h3>
      <p>${p.description || ""}</p>
      <div>₹${p.price}</div>
      <div>Stock: ${p.stock}</div>
      <button data-id="${p.id}" class="addBtn">Add to cart</button>
    `;
    container.appendChild(el);
  });
  document.querySelectorAll(".addBtn").forEach(b=>{
    b.addEventListener("click", ()=> addToCart(b.dataset.id));
  });
}

function getCart(){
  return JSON.parse(localStorage.getItem("cart") || "[]");
}
function saveCart(c){ localStorage.setItem("cart", JSON.stringify(c)); updateCartCount(); }

async function addToCart(productId){
  // if product exists increment qty
  const cart = getCart();
  const idx = cart.findIndex(i => i.product_id === productId);
  if(idx >= 0){
    cart[idx].quantity += 1;
  } else {
    cart.push({product_id: productId, quantity: 1});
  }
  saveCart(cart);
  alert("Added to cart");
}

function updateCartCount(){
  const count = getCart().reduce((s,i)=>s+i.quantity,0);
  document.getElementById("cartCount").innerText = count;
}

document.getElementById("viewCartBtn").addEventListener("click", showCart);
document.getElementById("closeCart").addEventListener("click", ()=>{ document.getElementById("cartModal").classList.add("hidden"); });
document.getElementById("placeOrder").addEventListener("click", placeOrder);

async function showCart(){
  const cart = getCart();
  if(cart.length === 0){
    alert("Cart is empty");
    return;
  }
  // fetch product details for each item
  const items = [];
  let total = 0;
  for(const it of cart){
    const res = await fetch(`${API}/products/${it.product_id}`);
    if(!res.ok) continue;
    const p = await res.json();
    const subtotal = p.price * it.quantity;
    items.push({product: p, quantity: it.quantity, subtotal});
    total += subtotal;
  }
  const list = document.getElementById("cartList");
  list.innerHTML = "";
  items.forEach(i => {
    const li = document.createElement("li");
    li.textContent = `${i.product.name} x ${i.quantity} = ₹${i.subtotal}`;
    list.appendChild(li);
  });
  document.getElementById("cartTotal").innerText = total.toFixed(2);
  document.getElementById("cartModal").classList.remove("hidden");
}

async function placeOrder(){
  const cart = getCart();
  if(cart.length === 0) return alert("Cart empty");
  const customer = {
    name: document.getElementById("custName").value,
    email: document.getElementById("custEmail").value,
    address: document.getElementById("custAddress").value
  };
  if(!customer.name || !customer.email || !customer.address) return alert("Fill customer details");
  const payload = {customer, items: cart};
  const res = await fetch(`${API}/orders`, {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify(payload)
  });
  if(res.ok){
    const j = await res.json();
    alert("Order placed. Order ID: " + j.order_id + " Total: ₹" + j.total);
    localStorage.removeItem("cart");
    updateCartCount();
    document.getElementById("cartModal").classList.add("hidden");
  } else {
    const err = await res.json();
    alert("Error: " + (err.error || "unknown"));
  }
}

window.onload = async () => {
  // update API base if running via direct IP (for local testing you may set API variable)
  // e.g. API = "http://localhost:30080";
  await fetchProducts();
  updateCartCount();
}
