{
  const form = document.getElementById('generateForm');
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const formData = new FormData(form);
    const idS = formData.get('id');
    let id;
    try {
      id = BigInt(idS)
      if (id < 1 || id > 2n ** 63n - 1n) {
        throw undefined;
      }
    }
    catch {
      alert('Bad ID')
      return;
    }
    const submitButton = document.getElementById('generateFormSubmit');
    submitButton.disabled = true;
    try {
      const response = await fetch(`/api/data/generate/${id}`, {
        method: 'POST',
      });
      if (response.status === 409) {
        alert(`Data with the specified ID already exists`);
      }
      else if (response.status === 201) {
        alert('Success')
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
  })
}
{
  const form = document.getElementById('getForm');
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const formData = new FormData(form);
    const idS = formData.get('id');
    let id;
    try {
      id = BigInt(idS)
      if (id < 1 || id > 2n ** 63n - 1n) {
        throw undefined;
      }
    }
    catch {
      alert('Bad ID')
      return;
    }
    const submitButton = document.getElementById('getFormSubmit');
    submitButton.disabled = true;
    try {
      const response = await fetch(`/api/data/get/${id}`, {
        method: 'GET',
      });
      if (response.status === 404) {
        alert(`Data with the specified ID does not exist`)
      }
      else if (response.status === 200) {
        const { created_at, entropy } = await response.json();
        alert(`Entropy: ${entropy}\nCreated at: ${created_at}`);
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
  })
}

fetch('/api/auth/profile', {
  method: 'GET',
  headers: {
    'Accept': 'application/json'
  }
}).then(response => {
  if (response.status === 204) {
    window.location.replace(`/login`);
  }
  else if (response.status === 200) {
    response.json().then(({ username }) => {
      document.getElementById('usernamePar').innerText = `User: ${username}`;
    }).catch(alert);
  }
  else {
    alert(`Unexpected status: ${response.status}`)
  }
}).catch(alert);
