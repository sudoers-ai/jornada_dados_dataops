# 🪟 Preparando o Windows (WSL2)

> ⬅️ [README principal](../README.md)

Este laboratório roda em containers Linux. No Windows, use o **WSL2** (uma distribuição
Ubuntu dentro do Windows) e o **Docker Desktop**. Faça tudo no terminal do **Ubuntu**, não
no PowerShell.

## 1. Instalar o WSL2

No **PowerShell como administrador**:

```powershell
wsl --install -d Ubuntu
```

Reinicie se for pedido. Abra o **Ubuntu** pelo menu Iniciar e crie seu usuário Linux.

## 2. Docker Desktop

- Instale o **Docker Desktop** e, em *Settings → Resources → WSL Integration*, ligue a
  integração com o **Ubuntu**.
- Em *Settings → Resources*, deixe pelo menos **4 GB** de memória para o Docker.

## 3. Clonar e rodar no Ubuntu

```bash
sudo apt update && sudo apt install -y git make
mkdir -p ~/jornada && cd ~/jornada
git clone https://github.com/sudoers-ai/jornada_dados_dataops.git
cd jornada_dados_dataops
make verificar
make subir
```

## Dicas

- **Guarde o projeto dentro do Linux** (ex.: `~/jornada/jornada_dados_dataops`), não em
  `/mnt/c/...`: dentro do Linux é muito mais rápido.
- Os endereços (http://localhost:9640 etc.) abrem no navegador do Windows normalmente.
- Porta ocupada? Troque no `.env` (ele é criado sozinho a partir do `.env.example`).
