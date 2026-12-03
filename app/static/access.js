const button=document.getElementById('contraste');
function aplicar(ativo){document.body.classList.toggle('contrast',ativo);button.setAttribute('aria-pressed',String(ativo));button.textContent='Alto contraste: '+(ativo?'ativado':'desativado');}
let ativo=false;try{ativo=localStorage.getItem('doafacil-contraste')==='1';}catch(e){}aplicar(ativo);
button.addEventListener('click',()=>{ativo=!ativo;aplicar(ativo);try{localStorage.setItem('doafacil-contraste',ativo?'1':'0');}catch(e){}});
