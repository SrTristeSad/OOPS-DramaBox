# OOPS DramaBox

Downloader independente para Debian, sem API ou Docker. Primeira etapa: planejamento de importações autorizadas, filtro PT-BR, reserva de disco. A classificação etária será responsabilidade da futura API; o downloader não filtra conteúdo por classificação. O adaptador Hotplot ainda não foi implementado; acesso gratuito não implica autorização de download.

Execute `python3 main.py --config config.json --catalog catalog.json` para verificar o planejamento. Nenhum vídeo é baixado nesta etapa.
