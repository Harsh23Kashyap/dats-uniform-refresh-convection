# website

Static Vite site for this study. Data comes from the validated results/eval files through `build/project_data.py`; `build/check_projection.py` compares each field back to its source.

```
npm ci
npm run build      # writes dist/
npm run check      # projection check
npm run preview    # serves on 127.0.0.1
```

`SITE_BASE` sets the base path (default `./`). `tools/check_export.py <file>` checks a JSON export from the case explorer.
