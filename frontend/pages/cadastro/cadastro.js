import "dotenv/config";
import express from "express";
import cors from "cors";
import pg from "pg";

const app = express();
app.use(express.json());
app.use(cors());

const pool = new pg.Pool(); 

// Cadastro 
app.post("/api/clientes", async (req, res) => {
  const { nome, cpf, telefone } = req.body;

  if (!nome || !cpf || !telefone) {
    return res.status(400).json({ erro: "Preencha todos os campos." });
  }

  const cpfLimpo = cpf.replace(/\D/g, "");
  const telLimpo = telefone.replace(/\D/g, "");

  if (cpfLimpo.length !== 11) {
    return res.status(400).json({ erro: "CPF inválido." });
  }
  if (nome.length > 60) {
    return res.status(400).json({ erro: "Nome deve ter no máximo 60 caracteres." });
  }

  const client = await pool.connect();
  try {
    await client.query("BEGIN");

    await client.query(
      "INSERT INTO Cliente (Nome_Completo, CPF) VALUES ($1, $2)",
      [nome, cpfLimpo]
    );

    await client.query(
      "INSERT INTO Telefone (Numero, CPF) VALUES ($1, $2)",
      [telLimpo, cpfLimpo]
    );

    await client.query("COMMIT");
    res.status(201).json({ mensagem: "Cadastro realizado com sucesso!" });
  } catch (err) {
    await client.query("ROLLBACK");
    if (err.code === "23505") {
      return res.status(409).json({ erro: "CPF já cadastrado." });
    }
    console.error(err);
    res.status(500).json({ erro: "Erro interno no servidor." });
  } finally {
    client.release();
  }
});

//  Consulta 
app.get("/api/clientes", async (req, res) => {
  const { cpf, nome } = req.query;
  let sql = `
    SELECT CL.CPF, CL.Nome_Completo
    FROM Cliente AS CL
    WHERE 1=1`;
  const params = [];

  if (cpf) {
    params.push(cpf);
    sql += ` AND CL.CPF = $${params.length}`;
  }
  if (nome) {
    params.push(nome);
    sql += ` AND CL.Nome_Completo = $${params.length}`;
  }

  try {
    const { rows } = await pool.query(sql, params);
    res.json(rows);
  } catch (err) {
    console.error(err);
    res.status(500).json({ erro: "Erro interno no servidor." });
  }
});

app.listen(3000, () => console.log("API rodando em http://localhost:3000"));

const form = document.querySelector(".formulario");

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const dados = Object.fromEntries(new FormData(form));

  try {
    const resp = await fetch("http://localhost:3000/api/clientes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(dados),
    });

    const resultado = await resp.json();

    if (resp.ok) {
      window.location.replace("/frontend/pages/clientes/clientes.html");
    } else {
      alert(resultado.erro);
    }
  } catch (err) {
    alert("Não foi possível conectar ao servidor.");
  }
});

document.querySelector(".fechar").addEventListener("click", () => {
  window.location.href = "/frontend/pages/home/home.html";
});