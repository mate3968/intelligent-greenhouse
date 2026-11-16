// Sign-in for the dashboard.
// The page shows only the sign-in form until a user with a role signs in.
// Then the dashboard itself (app.js) is loaded. Roles are stored in the
// database under roles/<user id> and can only be changed in the Firebase console.

import { firebaseConfig } from "./firebase-config.js";
import { initializeApp } from "https://www.gstatic.com/firebasejs/12.4.0/firebase-app.js";
import {
  getAuth, onAuthStateChanged, signInWithEmailAndPassword, signOut,
} from "https://www.gstatic.com/firebasejs/12.4.0/firebase-auth.js";
import { getDatabase, ref, get } from "https://www.gstatic.com/firebasejs/12.4.0/firebase-database.js";

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const $ = (id) => document.getElementById(id);

// The ESP32's own account has the role "device" and cannot open the dashboard.
const ROLE_NAMES = { admin: "Administrator", user: "General User" };

let dashboardLoaded = false;
let loginMessage = "";

function showLogin() {
  $("app").hidden = true;
  $("user").hidden = true;
  $("login").hidden = false;
  $("login-message").textContent = loginMessage;
  loginMessage = "";
}

onAuthStateChanged(auth, async (user) => {
  if (!user) {
    // After a sign-out, reload so the dashboard's database listeners are dropped.
    if (dashboardLoaded) location.reload();
    else showLogin();
    return;
  }

  let role = null;
  try {
    role = (await get(ref(getDatabase(app), `roles/${user.uid}`))).val();
  } catch {
    // No permission to read a role means the account has none.
  }
  if (!ROLE_NAMES[role]) {
    loginMessage = "This account has no access to the dashboard.";
    await signOut(auth);
    return;
  }

  document.body.dataset.role = role;
  $("user-name").textContent = `${user.email} · ${ROLE_NAMES[role]}`;
  $("login").hidden = true;
  $("user").hidden = false;
  $("app").hidden = false;
  if (!dashboardLoaded) {
    dashboardLoaded = true;
    await import("./app.js");
  }
});

$("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  $("login-message").textContent = "";
  form.elements.submit.disabled = true;
  try {
    await signInWithEmailAndPassword(auth, form.elements.email.value.trim(), form.elements.password.value);
    form.reset();
  } catch {
    $("login-message").textContent = "Wrong email or password.";
  } finally {
    form.elements.submit.disabled = false;
  }
});

$("sign-out").addEventListener("click", () => signOut(auth));
