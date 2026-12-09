"""Session cart: no login needed. Each line = one service + optional package."""
from decimal import Decimal

from services.models import Service, ServicePackage

CART_KEY = "cart"
LOCATION_KEY = "chosen_location"   # set when a visitor opens a city page (Locations menu)


def set_location(request, city):
    request.session[LOCATION_KEY] = {"city_id": city.id, "label": f"{city.name}, {city.country.name}",
                                      "city": city.name, "country": city.country.name, "slug": city.slug}


def clear_location(request):
    request.session.pop(LOCATION_KEY, None)


def chosen_location(request):
    return request.session.get(LOCATION_KEY)


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.data = self.session.get(CART_KEY, {})

    def _save(self):
        self.session[CART_KEY] = self.data
        self.session.modified = True

    @staticmethod
    def make_key(service_id, package_id=None):
        return f"{service_id}:{package_id or 0}"

    def add(self, service, package=None, quantity=1, location=None):
        key = self.make_key(service.id, package.id if package else None)
        line = self.data.get(key, {"service_id": service.id, "package_id": package.id if package else None, "quantity": 0})
        line["quantity"] = max(1, min(10, line["quantity"] + int(quantity)))
        if location:
            line["location"] = location
        self.data[key] = line
        self._save()

    def set_quantity(self, key, quantity):
        if key in self.data:
            if quantity <= 0:
                del self.data[key]
            else:
                self.data[key]["quantity"] = min(10, quantity)
            self._save()

    def remove(self, key):
        if key in self.data:
            del self.data[key]
            self._save()

    def clear(self):
        self.data = {}
        self._save()

    def lines(self):
        service_ids = [l["service_id"] for l in self.data.values()]
        services = {s.id: s for s in Service.objects.filter(id__in=service_ids, is_active=True).prefetch_related("packages")}
        package_ids = [l["package_id"] for l in self.data.values() if l.get("package_id")]
        packages = {p.id: p for p in ServicePackage.objects.filter(id__in=package_ids, is_active=True)}
        result, stale = [], []
        for key, line in self.data.items():
            service = services.get(line["service_id"])
            package = packages.get(line.get("package_id")) if line.get("package_id") else None
            if not service or service.price_on_call or (line.get("package_id") and not package):
                stale.append(key)
                continue
            price = service.price_for(package)
            result.append({
                "key": key, "service": service, "package": package, "quantity": line["quantity"],
                "price": price, "line_total": price * line["quantity"],
                "location": line.get("location") or {},
            })
        for key in stale:
            del self.data[key]
        if stale:
            self._save()
        return result

    def __len__(self):
        return sum(l["quantity"] for l in self.data.values())

    def subtotal(self, lines=None):
        lines = lines if lines is not None else self.lines()
        return sum((l["line_total"] for l in lines), Decimal("0"))
