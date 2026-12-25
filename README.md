# OOPS DramaBox

Downloader independente para Debian, sem API ou Docker. Primeira etapa: planejamento de importações autorizadas, filtro PT-BR, reserva de disco. A classificação etária será responsabilidade da futura API; o downloader não filtra conteúdo por classificação. O adaptador Hotplot ainda não foi implementado; acesso gratuito não implica autorização de download.

Execute `python3 main.py --config config.json --catalog catalog.json` para verificar o planejamento. Nenhum vídeo é baixado nesta etapa.

## Instalação no Debian

Execute `sudo sh install.sh`. Configure um banco PostgreSQL e a variável DRAMABOX_DSN em /etc/dramabox.env (arquivo restrito ao root). Ajuste /opt/dramabox/config.json e forneça um catálogo local autorizado em /opt/dramabox/catalog.json. O usuário dramabox precisa ter acesso de leitura aos arquivos de origem e escrita na biblioteca.

Teste com `sudo systemctl start dramabox.service` e consulte `sudo journalctl -u dramabox.service`. Depois habilite `sudo systemctl enable --now dramabox.timer`.

O importador preserva metadados em JSON. Não há filtro etário nem integração remota nesta versão.
