# Quadro formatado do /laude (só quando o usuário pedir formatação)

Um `show_widget` por exame; antes do primeiro da conversa, o `read_me` do Visualizer (módulo `interactive`).
- Formato do quadro: copiar o molde abaixo, sem mudar estilo nem script; trocar só o conteúdo do cartão `L` e do bloco de alerta. Título do exame centralizado e em negrito; cabeçalhos de seção (`Técnica:`, `Análise:`, `Medidas:`, `Conclusão:`, `Nota:`, `Observação:` e afins) em `<b>`; no laudo comparativo, também em `<b>` a frase de abertura inteira com a data, `Permanecendo:`, `Achados adicionais:` e qualquer outro subtítulo; o resto em texto normal. `<br>` entre frases da mesma seção; `<br><br>` só entre seções. Texto com `<`, `>` e `&` escapados (`&lt;`, `&gt;`, `&amp;`). O botão copia o cartão como `text/html` e `text/plain`, com alternativa por seleção.
```html
<h2 class="sr-only">Laudo</h2>
<div style="display:flex;align-items:center;gap:8px;margin-bottom:8px"><button onclick="cp()"><i class="ti ti-copy" aria-hidden="true"></i> Copiar</button><span id="st" style="font-size:13px;color:var(--text-secondary)"></span></div>
<div id="L" style="border:0.5px solid var(--border);border-radius:12px;padding:1rem 1.25rem;font-size:14px;line-height:1.6;color:var(--text-primary)"><div style="text-align:center"><b>TÍTULO</b></div><br><b>Técnica:</b><br>…<br><br><b>Análise:</b><br>…<br><br><b>Conclusão:</b><br>…</div>
<div style="margin-top:12px;border:0.5px solid var(--border-danger);background:var(--bg-danger);color:var(--text-danger);border-radius:12px;padding:.75rem 1rem;font-size:13px"><b>⚠ Conferir antes de liberar</b><br>item 1<br>item 2</div>
<script>function cp(){var e=document.getElementById('L'),s=document.getElementById('st');function f(){var r=document.createRange();r.selectNodeContents(e);var g=getSelection();g.removeAllRanges();g.addRange(r);var ok=false;try{ok=document.execCommand('copy')}catch(x){}g.removeAllRanges();s.textContent=ok?'Copiado (modo alternativo)':'O navegador bloqueou a cópia'}try{navigator.clipboard.write([new ClipboardItem({'text/html':new Blob([e.innerHTML],{type:'text/html'}),'text/plain':new Blob([e.innerText],{type:'text/plain'})})]).then(function(){s.textContent='Copiado com formatação'},f)}catch(x){f()}}</script>
```
- O `div` vermelho só entra quando houver item a conferir, com os itens da seção SAÍDA do SKILL.md, no lugar da lista fora do quadro.
