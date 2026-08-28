/* ==========================================================================
   GREEN MART — script.js
   Handles: add-to-cart, quantity +/-, remove-from-cart, toast feedback.

   These functions call your Flask backend (app.py). Wire up matching
   routes there — suggested contract below. Every function fails
   gracefully (shows a toast) if the route isn't built yet, so the
   frontend still works while you finish the Python side.

   Suggested Flask routes:
     POST /cart/add        body: { product_id, quantity }   -> { success, cart_count }
     POST /cart/update     body: { product_id, quantity }   -> { success, cart_count, subtotal }
     POST /cart/remove     body: { product_id }             -> { success, cart_count, subtotal }
   ========================================================================== */

const CART_ADD_URL    = "/cart/add";
const CART_UPDATE_URL = "/cart/update";
const CART_REMOVE_URL = "/cart/remove";

document.addEventListener("DOMContentLoaded", () => {
  // Wire up every "+" button on product cards / listing / home page
  document.querySelectorAll(".add-cart-btn[data-product-id]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const productId = btn.getAttribute("data-product-id");
      addToCart(productId, 1);
    });
  });

  // Wire up the "Add to Cart" button on the product detail page
  const detailBtn = document.getElementById("add-to-cart-btn");
  if (detailBtn) {
    detailBtn.addEventListener("click", () => {
      const productId = detailBtn.getAttribute("data-product-id");
      const qtyInput = document.getElementById("qty-input");
      const qty = qtyInput ? parseInt(qtyInput.value, 10) || 1 : 1;
      addToCart(productId, qty);
    });
  }

  // Wire up cart page quantity inputs (typed directly, not just +/-)
  document.querySelectorAll(".cart-qty-input").forEach((input) => {
    input.addEventListener("change", () => {
      const productId = input.getAttribute("data-product-id");
      const qty = parseInt(input.value, 10) || 1;
      setCartQuantity(productId, qty);
    });
  });
});

/* ---------------------------------------------------------------------- */
/* Add to cart                                                            */
/* ---------------------------------------------------------------------- */
async function addToCart(productId, quantity) {
  try {
    const res = await fetch(CART_ADD_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_id: productId, quantity }),
    });
    if (!res.ok) throw new Error("Request failed");
    const data = await res.json();
    updateCartBadge(data.cart_count);
    showToast("Added to cart");
  } catch (err) {
    console.warn("addToCart: backend route not ready yet ->", err);
    showToast("Add-to-cart route not connected yet");
  }
}

/* ---------------------------------------------------------------------- */
/* Update quantity via +/- buttons on the cart page                       */
/* ---------------------------------------------------------------------- */
async function updateCart(productId, delta) {
  const row = document.querySelector(`tr[data-product-id="${productId}"]`);
  const input = row ? row.querySelector(".cart-qty-input") : null;
  let newQty = 1;
  if (input) {
    newQty = Math.max(1, (parseInt(input.value, 10) || 1) + delta);
    input.value = newQty;
  }
  await setCartQuantity(productId, newQty);
}

async function setCartQuantity(productId, quantity) {
  try {
    const res = await fetch(CART_UPDATE_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_id: productId, quantity }),
    });
    if (!res.ok) throw new Error("Request failed");
    const data = await res.json();
    updateCartBadge(data.cart_count);
    // Reload so line totals / subtotal recalculated server-side are shown
    window.location.reload();
  } catch (err) {
    console.warn("setCartQuantity: backend route not ready yet ->", err);
    showToast("Cart update route not connected yet");
  }
}

/* ---------------------------------------------------------------------- */
/* Remove item from cart                                                  */
/* ---------------------------------------------------------------------- */
async function removeFromCart(productId) {
  try {
    const res = await fetch(CART_REMOVE_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_id: productId }),
    });
    if (!res.ok) throw new Error("Request failed");
    const row = document.querySelector(`tr[data-product-id="${productId}"]`);
    if (row) row.remove();
    const data = await res.json();
    updateCartBadge(data.cart_count);
    showToast("Removed from cart");
    if (data.cart_count === 0) window.location.reload();
  } catch (err) {
    console.warn("removeFromCart: backend route not ready yet ->", err);
    showToast("Remove route not connected yet");
  }
}

/* ---------------------------------------------------------------------- */
/* Small UI helpers                                                       */
/* ---------------------------------------------------------------------- */
function updateCartBadge(count) {
  if (typeof count !== "number") return;
  document.querySelectorAll(".cart-count").forEach((el) => (el.textContent = count));
}

let toastTimer = null;
function showToast(message) {
  const toast = document.getElementById("toast");
  const msg = document.getElementById("toast-msg");
  if (!toast || !msg) return;
  msg.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 2600);
}
