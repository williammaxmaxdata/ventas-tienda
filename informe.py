# Une las ventas de todas las tiendas y escribe el informe diario de la empresa.
# Funciona igual en tu ordenador y en GitHub.
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # en la nube no hay pantalla: el gráfico se guarda como imagen
import matplotlib.pyplot as plt
import pandas as pd

# La carpeta donde está este archivo, sea cual sea el ordenador
CARPETA = Path(__file__).parent
VENTAS = CARPETA / "ventas"
INFORME = CARPETA / "informe"
NECESARIAS = {"fecha", "producto", "unidades", "precio_unidad"}


def leer_ventas():
    """Lee todos los CSV de la carpeta. El nombre es tienda_AAAA-MM-DD.csv, uno por tienda y día."""
    tablas = []
    for archivo in sorted(VENTAS.glob("*.csv")):
        datos = pd.read_csv(archivo)
        faltan = NECESARIAS - set(datos.columns)
        if faltan:
            raise SystemExit(f"{archivo.name}: faltan las columnas {', '.join(sorted(faltan))}")
        datos["tienda"] = archivo.stem.split("_")[0].title()
        tablas.append(datos)
    if not tablas:
        raise SystemExit("No hay archivos CSV en la carpeta ventas")
    ventas = pd.concat(tablas, ignore_index=True)
    ventas["fecha"] = pd.to_datetime(ventas["fecha"])
    ventas["importe"] = ventas["unidades"] * ventas["precio_unidad"]
    return ventas


def euros(valor):
    return f"{valor:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def variacion(actual, anterior):
    if not anterior:
        return "sin datos"
    return f"{(actual / anterior - 1) * 100:+.1f} %".replace(".", ",")


def escribir_informe(ventas):
    fechas = sorted(ventas["fecha"].unique())
    ultimo = pd.Timestamp(fechas[-1])
    mes = ventas[(ventas["fecha"].dt.year == ultimo.year) & (ventas["fecha"].dt.month == ultimo.month)]
    hoy = ventas[ventas["fecha"] == ultimo].groupby("tienda")["importe"].sum()
    antes = ventas[ventas["fecha"] == fechas[-2]].groupby("tienda")["importe"].sum() if len(fechas) > 1 else {}
    acumulado = mes.groupby("tienda")["importe"].sum().sort_values(ascending=False)

    lineas = [f"# Ventas del {ultimo:%d/%m/%Y}", "",
              f"**Total del día:** {euros(hoy.sum())}  ",
              f"**Acumulado del mes:** {euros(acumulado.sum())}", "",
              "| Tienda | Ventas del día | Frente al día anterior | Acumulado del mes |",
              "| --- | --- | --- | --- |"]
    for tienda, total in acumulado.items():
        if tienda in hoy:
            dia, cambio = euros(hoy[tienda]), variacion(hoy[tienda], antes.get(tienda))
        else:
            dia, cambio = "no enviado", "-"
        lineas.append(f"| {tienda} | {dia} | {cambio} | {euros(total)} |")

    sin_enviar = sorted(set(ventas["tienda"]) - set(hoy.index))
    if sin_enviar:
        lineas += ["", f"**Falta el archivo de:** {', '.join(sin_enviar)}"]

    productos = mes.groupby("producto")["unidades"].sum().sort_values(ascending=False).head(3)
    lineas += ["", "## Productos más vendidos del mes", ""]
    lineas += [f"{i}. {p}: {u} unidades" for i, (p, u) in enumerate(productos.items(), 1)]
    lineas += ["", "![Ventas por día](ventas_por_dia.png)", ""]

    INFORME.mkdir(exist_ok=True)
    (INFORME / "informe.md").write_text("\n".join(lineas), encoding="utf-8")

    por_dia = mes.pivot_table(index="fecha", columns="tienda", values="importe", aggfunc="sum")
    fig, eje = plt.subplots(figsize=(9, 4))
    for tienda, color in zip(por_dia.columns, ["#13AEEA", "#F7B500", "#8DC63F"] * 10):
        eje.plot(por_dia.index.strftime("%d/%m"), por_dia[tienda], marker="o", color=color, label=tienda)
    eje.set_title("Ventas por día y tienda, mes en curso (€)", loc="left")
    eje.set_ylim(0)
    paso = max(1, len(por_dia) // 10)
    eje.set_xticks(range(0, len(por_dia), paso))
    eje.legend(frameon=False, ncols=3)
    eje.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(INFORME / "ventas_por_dia.png", dpi=110)
    plt.close(fig)
    return "\n".join(lineas)


if __name__ == "__main__":
    print(escribir_informe(leer_ventas()))
