# Plik poprawki.py

`render.py` otwiera `baza.blend`, uruchamia `poprawki.py`, sprawdza wymiary i renderuje. Plik zaczyna za każdym razem od bazy, więc zawiera **wszystkie** dotychczasowe zmiany. Jednostki: metry. Dostępne: `bpy`, `math`, `scena`.

Zacznij od listy obiektów: `python3 SKRYPTY/render.py cook/baza.blend --lista`.

## Światło i kolor całości
```python
scena.view_settings.exposure = 0.1
slonce = bpy.data.objects["slonce"]
slonce.data.energy = 4
slonce.data.color = (1.0, 0.93, 0.84)      # cieplejsze
slonce.data.angle = 0.05                    # mniejsze = ostrzejszy cień
```
Szary obraz: najpierw ekspozycja i siła światła tła, dopiero potem kolory materiałów.

## Materiał bez pobierania tekstur
Materiały są wspólne dla wielu obiektów, więc zmiana obejmie wszystkie.
```python
m = bpy.data.materials["NAZWA"]
n, l = m.node_tree.nodes, m.node_tree.links
b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
szum = n.new("ShaderNodeTexNoise"); szum.inputs["Scale"].default_value = 12
wyp = n.new("ShaderNodeBump"); wyp.inputs["Strength"].default_value = 0.15
l.new(szum.outputs[0], wyp.inputs["Height"]); l.new(wyp.outputs["Normal"], b.inputs["Normal"])
```

Słoje drewna: ten sam układ, ale szum rozciągnięty i podłączony do koloru.
```python
m = bpy.data.materials["drewno"]
n, l = m.node_tree.nodes, m.node_tree.links
b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
wsp = n.new("ShaderNodeTexCoord"); sk = n.new("ShaderNodeMapping"); sk.inputs["Scale"].default_value = (2, 40, 40)
szum = n.new("ShaderNodeTexNoise"); szum.inputs["Scale"].default_value = 1.5; szum.inputs["Detail"].default_value = 8
kol = n.new("ShaderNodeValToRGB")
kol.color_ramp.elements[0].position, kol.color_ramp.elements[0].color = 0.3, (0.30, 0.16, 0.07, 1)
kol.color_ramp.elements[1].position, kol.color_ramp.elements[1].color = 0.7, (0.62, 0.40, 0.22, 1)
l.new(wsp.outputs["Object"], sk.inputs["Vector"]); l.new(sk.outputs["Vector"], szum.inputs["Vector"])
l.new(szum.outputs[0], kol.inputs["Fac"]); l.new(kol.outputs["Color"], b.inputs["Base Color"])
```

## Miękkie krawędzie
```python
for o in scena.objects:
    if o.type == "MESH" and o.name.startswith("sofa"):
        f = o.modifiers.new("faza", "BEVEL"); f.width = 0.015; f.segments = 3
```

## Dokładniejszy mebel w miejsce bryły
Ukryj bryłę i oznacz nowe obiekty polem `zamiast` z jej nazwą (kilka nazw po przecinku). Razem muszą mieć ten sam obrys co bryła, z tolerancją 3 cm.
```python
bryla = bpy.data.objects["komoda"]; bryla.hide_render = True
# ... utwórz nowy obiekt `nowa` ...
nowa["zamiast"] = "komoda"
```

## Dodatki
Drobne przedmioty (książki, wazon, koc, roślina) wolno dodać z polem `nowa["dodatek"] = True`. Nie dodawaj mebli ani niczego, co udaje okno, drzwi lub instalację.
