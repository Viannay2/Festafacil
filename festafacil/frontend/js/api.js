/*
 * Endereço base da API. Enquanto estamos testando na sua máquina,
 * fica assim mesmo. Quando publicar de verdade, troca pelo endereço
 * real do servidor.
 */
const API_BASE_URL = "https://festafacil.onrender.com";

async function buscarCategorias() {
  const resposta = await fetch(`${API_BASE_URL}/publico/categorias`);
  if (!resposta.ok) throw new Error("Erro ao buscar categorias");
  return resposta.json();
}

async function buscarFornecedores(categoriaId) {
  let url = `${API_BASE_URL}/publico/fornecedores`;
  if (categoriaId) url += `?categoria_id=${categoriaId}`;

  const resposta = await fetch(url);
  if (!resposta.ok) throw new Error("Erro ao buscar fornecedores");
  return resposta.json();
}

async function buscarFornecedor(id) {
  const resposta = await fetch(`${API_BASE_URL}/publico/fornecedores/${id}`);
  if (!resposta.ok) throw new Error("Fornecedor não encontrado");
  return resposta.json();
}


// Erro genérico, mesmo se a API não responder nada no corpo.
async function mensagemDeErro(resposta, padrao) {
  try {
    const dados = await resposta.json();
    return dados.detail || padrao;
  } catch {
    return padrao;
  }
}

async function cadastrarFornecedor(dados) {
  const resposta = await fetch(`${API_BASE_URL}/auth/cadastro`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(dados),
  });

  if (!resposta.ok) {
    throw new Error(await mensagemDeErro(resposta, "Não foi possível cadastrar."));
  }
  return resposta.json();
}

async function fazerLogin(email, senha) {
  const resposta = await fetch(`${API_BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, senha }),
  });

  if (!resposta.ok) {
    throw new Error(await mensagemDeErro(resposta, "E-mail ou senha incorretos."));
  }
  return resposta.json(); // { access_token, token_type }
}


/* --------- A partir daqui: chamadas do painel, todas exigem login --------- */

function obterToken() {
  return localStorage.getItem("token_fornecedor");
}

function sairDoPainel() {
  localStorage.removeItem("token_fornecedor");
  window.location.href = "login.html";
}

// Toda chamada do painel passa por aqui: já manda o token, e se o token
// tiver expirado ou for inválido (401), manda a pessoa pro login de novo
// em vez de deixar a tela quebrada.
async function chamadaAutenticada(caminho, opcoes = {}) {
  const resposta = await fetch(`${API_BASE_URL}${caminho}`, {
    ...opcoes,
    headers: {
      ...(opcoes.headers || {}),
      Authorization: `Bearer ${obterToken()}`,
    },
  });

  if (resposta.status === 401) {
    sairDoPainel();
    throw new Error("Sessão expirada. Faça login novamente.");
  }
  if (!resposta.ok) {
    throw new Error(await mensagemDeErro(resposta, "Não foi possível completar a ação."));
  }
  if (resposta.status === 204) return null; // delete não devolve corpo
  return resposta.json();
}

const comJson = { "Content-Type": "application/json" };

function meuPerfil() {
  return chamadaAutenticada("/fornecedores/me");
}

function atualizarPerfil(dados) {
  return chamadaAutenticada("/fornecedores/me", {
    method: "PUT",
    headers: comJson,
    body: JSON.stringify(dados),
  });
}

function listarMeusServicos() {
  return chamadaAutenticada("/fornecedores/me/servicos");
}

function criarServico(dados) {
  return chamadaAutenticada("/fornecedores/me/servicos", {
    method: "POST",
    headers: comJson,
    body: JSON.stringify(dados),
  });
}

function removerServico(id) {
  return chamadaAutenticada(`/fornecedores/me/servicos/${id}`, { method: "DELETE" });
}

function listarMinhaAgenda() {
  return chamadaAutenticada("/fornecedores/me/agenda");
}

function marcarPeriodoOcupado(dados) {
  return chamadaAutenticada("/fornecedores/me/agenda", {
    method: "POST",
    headers: comJson,
    body: JSON.stringify(dados),
  });
}

function removerPeriodoOcupado(id) {
  return chamadaAutenticada(`/fornecedores/me/agenda/${id}`, { method: "DELETE" });
}


/* --------- Admin: autenticação por chave fixa, não por token --------- */

function obterChaveAdmin() {
  return localStorage.getItem("chave_admin");
}

function sairDoAdmin() {
  localStorage.removeItem("chave_admin");
  window.location.reload();
}

async function chamadaAdmin(caminho, opcoes = {}) {
  const resposta = await fetch(`${API_BASE_URL}${caminho}`, {
    ...opcoes,
    headers: {
      ...(opcoes.headers || {}),
      "X-Admin-Key": obterChaveAdmin(),
    },
  });

  if (resposta.status === 401) {
    // Chave errada ou vencida: esquece ela e deixa a tela pedir de novo.
    localStorage.removeItem("chave_admin");
    throw new Error("Chave de admin inválida.");
  }
  if (!resposta.ok) {
    throw new Error(await mensagemDeErro(resposta, "Não foi possível completar a ação."));
  }
  return resposta.json();
}

function listarPendentes() {
  return chamadaAdmin("/admin/fornecedores/pendentes");
}

function aprovarFornecedor(id) {
  return chamadaAdmin(`/admin/fornecedores/${id}/aprovar`, { method: "POST" });
}

function reprovarFornecedor(id) {
  return chamadaAdmin(`/admin/fornecedores/${id}/reprovar`, { method: "POST" });
}
