# Price Intelligence Engine

Motor local para comparar ofertas reales usando:

- €/kg
- €/kg proteína real
- score calidad/precio
- señal BUY / WAIT
- snapshots históricos
- diff contra captura anterior

## MVP actual

- HSN Evowhey
- HSN Evolate 2.0
- HSN Creatina
- MyProtein Impact Whey
- MyProtein Impact Whey Isolate

## Ejecutar

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m price_intel.cli
pytest
notepad .\data\reports\best_buy.md
```
