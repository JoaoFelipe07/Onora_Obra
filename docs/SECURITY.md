# Guia de Segurança

Este repositório acompanha apenas dados de demonstração e credenciais fictícias. Utilize as orientações abaixo para manter implantações privadas protegidas:

1. **Gire os segredos antes do deploy** – Gere novos valores para `SECRET_KEY`, `REFRESH_SECRET_KEY`, credenciais de banco e senhas de administradores em cada ambiente. Nunca reutilize os valores de demonstração.
2. **Isole arquivos de ambiente** – Armazene os `.env` fora do controle de versão e use o gerenciador de segredos da sua plataforma para restringir o acesso.
3. **Higienize conjuntos de dados** – Os fixtures fornecidos são sintéticos. Ao carregar dados reais, anonimize informações sensíveis e revise requisitos regulatórios antes de compartilhar dumps com a equipe.
4. **Use TLS em toda a pilha** – Termine HTTPS no gateway ou balanceador e mantenha o FastAPI atrás desse proxy seguro.
5. **Endureça os containers** – Mantenha as imagens atualizadas, execute verificações de dependências (`pip-audit`, `npm audit`) e defina limites de recursos nos manifestos do Compose/Kubernetes.
6. **Monitore e registre** – Ative os logs estruturados (já disponíveis) e encaminhe para o seu SIEM. Configure sondas nos endpoints `/health` e `/api/analytics/metrics`.
7. **Revise acessos com frequência** – As contas criadas pelo bootstrap são superusuárias. Substitua-as por identidades gerenciadas pela empresa e exija MFA.

Consulte o README para checklists operacionais e atualize este documento sempre que novas salvaguardas forem adicionadas.
