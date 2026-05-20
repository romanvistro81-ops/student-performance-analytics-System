function setMode(mode) {
    const actionInput = document.getElementById('form-action');
    const submitBtn = document.getElementById('submit-button');
    const subtitle = document.getElementById('subtitle-text');
    const btnLogin = document.getElementById('btn-login');
    const btnRegister = document.getElementById('btn-register');

    if (mode === 'login') {
        actionInput.value = 'login';
        submitBtn.innerText = 'Initialize Authentication';
        subtitle.innerText = 'Sign in to access the performance tracking node';
        btnLogin.classList.add('active');
        btnRegister.classList.remove('active');
    } else {
        actionInput.value = 'register';
        submitBtn.innerText = 'Generate Structural Account';
        subtitle.innerText = 'Provision a new security credential record';
        btnLogin.classList.remove('active');
        btnRegister.classList.add('active');
    }
}