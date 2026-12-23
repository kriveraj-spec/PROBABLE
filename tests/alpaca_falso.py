"""Alpaca de mentira con las reglas de cuenta única que rechazaron órdenes el 23-dic-2026."""

from types import SimpleNamespace


class AlpacaFalso:
    def __init__(self, posiciones=None, precios=None, sin_corto=(), lento=()):
        self.pos, self.precios = dict(posiciones or {}), precios or {}
        self.sin_corto, self.lento, self.ordenes = set(sin_corto), set(lento), []

    def get_all_positions(self):
        return [SimpleNamespace(symbol=s, qty=str(q)) for s, q in self.pos.items() if q]

    def submit_order(self, req):
        s, q, compra = req.symbol, float(req.qty), req.side.value == "buy"
        pos = self.pos.get(s, 0.0)
        if any(o.symbol == s and not o.filled_at and (o.side.value == "buy") != compra for o in self.ordenes):
            raise RuntimeError("potential wash trade detected")
        delta = q if compra else -q
        if pos * delta < 0 and q > abs(pos) + 1e-9:
            raise RuntimeError("insufficient qty available for order")
        if not compra and pos <= 0 and (q != int(q) or s in self.sin_corto):
            raise RuntimeError("cannot be sold short")
        o = SimpleNamespace(id=f"o{len(self.ordenes)}", symbol=s, qty=q, side=req.side, filled_at=None, filled_qty="0",
                            filled_avg_price=None)
        self.ordenes.append(o)
        if s not in self.lento:
            self.llenar(o)
        return o

    def llenar(self, o):
        p = self.precios.get(o.symbol, 100.0)
        o.filled_at, o.filled_qty = "ya", str(o.qty)
        o.filled_avg_price = str(p[o.side.value] if isinstance(p, dict) else p)
        self.pos[o.symbol] = round(self.pos.get(o.symbol, 0.0) + (o.qty if o.side.value == "buy" else -o.qty), 9)

    def get_order_by_id(self, i):
        return next(o for o in self.ordenes if o.id == i)

    def cancel_order_by_id(self, i):
        self.ordenes = [o if o.id != i else SimpleNamespace(**{**o.__dict__, "filled_at": "cancelada"}) for o in self.ordenes]
