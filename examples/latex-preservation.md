# LaTeX Preservation

## Input

```latex
As shown in Fig.~\ref{fig:main}, we can clearly see that the response got to 95\% ($p < 0.05$), and this very significant result was consistent with Smith et al.~\cite{smith2025}.
```

## Refined text

```latex
As shown in Fig.~\ref{fig:main}, the response reached 95\% ($p < 0.05$). This result was consistent with Smith et al.~\cite{smith2025}.
```

## Why it is better

- `清晰度`：用直接动词 `reached` 取代口语化的 `we can clearly see` 和 `got to`。
- `主张强度`：删除没有额外统计含义的 `very significant`，同时保留原始 `$p < 0.05$`。
- `格式保护`：`\ref{fig:main}`、`95\%`、`$p < 0.05$` 和 `\cite{smith2025}` 均保持不变。
