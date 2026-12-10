---
title: Perfis de câmera
description: Use máscaras e ROI para reduzir falsos positivos por cena.
---

Um **perfil de câmera** descreve o que ignorar na imagem antes da detecção. Ele
é aplicado no frame reduzido da análise e pode ser reutilizado por vários vídeos.

![Editor de perfil com máscaras normalizadas](/screens/camera-profiles.png)

*Editor de perfil: máscaras normalizadas e prévia sobre a imagem.*

## Quando criar um perfil

Crie um perfil por câmera ou por tipo de cena quando houver:

- relógio/OSD que muda a cada segundo;
- nome da câmera ou logotipo fixo;
- áreas com movimento esperado que não importam (árvore, rua, semáforo);
- regiões privadas que não devem ser analisadas.

Sem máscaras, dígitos do relógio podem gerar eventos a cada segundo.

## Máscaras

Cada máscara é um retângulo normalizado em relação ao frame:

| Campo | Faixa | Descrição |
|---|---|---|
| `x`, `y` | 0–1 | canto superior esquerdo |
| `w`, `h` | 0–1 | largura e altura |

A UI edita em porcentagem e converte para frações. As máscaras são aplicadas
antes do cálculo de foreground, então a área mascarada não contribui para o
score nem para o bounding box.

Exemplo de perfil para uma câmera com OSD no topo direito e nome no rodapé
esquerdo:

| Região | X | Y | Largura | Altura |
|---|---:|---:|---:|---:|
| Relógio/OSD superior direito | 72% | 2% | 26% | 7% |
| Nome da câmera inferior esquerdo | 0% | 90% | 30% | 10% |

## ROI

`roi` limita a análise a uma região de interesse. Use quando só uma parte da
cena importa (portão, corredor, garagem). A ROI é armazenada como JSON e
preservada pela UI; máscaras continuam sendo aplicadas dentro dela.

## Configuração global

Alguns parâmetros valem para todos os perfis e vêm do ambiente:

| Variável | Padrão | Efeito |
|---|---:|---|
| `OJU_SAMPLE_FPS` | `1.0` | frames analisados por segundo |
| `OJU_ANALYSIS_WIDTH` | `640` | largura do frame reduzido |
| `OJU_ENABLE_VAAPI` | `true` | decode acelerado quando disponível |

Aumentar o FPS melhora a sensibilidade a movimentos rápidos ao custo de CPU.
Reduzir a largura acelera a análise e perde detalhes pequenos.

## Boas práticas

1. Use o vídeo de referência da câmera para desenhar as máscaras.
2. Não mascare a área de interesse inteira: comece pelas regiões fixas.
3. Reanalise o vídeo depois de mudar o perfil e compare a contagem de eventos.
4. Nomeie perfis por local (`Portaria`, `Garagem`) para facilitar a operação.
5. Evite perfis genéricos demais; máscaras erradas escondem movimento real.

## API

Perfis são escopados por organização:

```http
GET    /api/v1/orgs/{slug}/profiles
POST   /api/v1/orgs/{slug}/profiles
PUT    /api/v1/orgs/{slug}/profiles/{id}
DELETE /api/v1/orgs/{slug}/profiles/{id}
```

A escrita exige `profiles.manage`.

## Próximos passos

- [Eventos e revisão](/user-guide/events/)
- [Variáveis de ambiente](/reference/environment/)
