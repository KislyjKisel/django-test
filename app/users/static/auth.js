const submitButton = document.getElementById('submitButton');
const registrationForm = document.getElementById('registrationForm');
const loginForm = document.getElementById('loginForm');
const form = registrationForm ?? loginForm;
const isLogin = registrationForm === null;

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  const username = formData.get('username');
  const password = formData.get('password');
  if (username.length < 4) {
    alert('Username is too short');
    return;
  }
  if (username.length > 32) {
    alert('Username is too long');
    return;
  }
  if (!/^[\x21-\x7E]+$/.test(username)) {
    alert('Username contains invalid characters');
    return;
  }
  if (password.length < 4) {
    alert('Password is too short');
    return;
  }
  if (password.length > 32) {
    alert('Password is too long');
    return;
  }
  if (!/^[\x21-\x7E]+$/.test(password)) {
    alert('Password contains invalid characters');
    return;
  }
  submitButton.disabled = true;
  try {
    const suffix = isLogin ? 'login' : 'register';
    const response = await fetch(`/api/auth/${suffix}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ username, password }),
    });
    if ((isLogin && response.status === 200) || (!isLogin && response.status === 201)) {
      window.location.href = '/';
    }
    else if (isLogin && response.status === 400) {
      alert('Wrong password');
    }
    else if (isLogin && response.status === 404) {
      alert('User does not exist');
    }
    else if (!isLogin && response.status === 409) {
      alert('User already exists');
    }
    else {
      alert(`Unexpected status: ${response.status}`);
    }

  } catch (error) {
    alert(error);
  }
  finally {
    submitButton.disabled = false;
  }
});

fetch('/api/auth/profile', {
  method: 'GET',
  headers: {
    'Accept': 'application/json'
  }
}).then(response => {
  if (response.status === 200) {
    response.json().then(({ username }) => {
      window.location.replace(`/`);
    }).catch(alert);
  }
  else if (response.status !== 204) {
    alert(`Unexpected status: ${response.status}`)
  }
}).catch(alert);
