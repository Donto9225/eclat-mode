import urllib.request
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from products.models import Category, Product


class Command(BaseCommand):
    help = "Crée des catégories et produits de démonstration informatiques avec images"

    def handle(self, *args, **options):
        # Suppression des anciens produits et catégories pour repartir sur une base propre
        Product.objects.all().delete()
        Category.objects.all().delete()
        self.stdout.write(self.style.WARNING("Anciens produits et catégories supprimés."))

        categories_data = ["Ordinateurs", "Composants", "Périphériques", "Réseau"]
        categories = {}
        for name in categories_data:
            category, created = Category.objects.get_or_create(name=name)
            categories[name] = category
            if created:
                self.stdout.write(self.style.SUCCESS(f"Catégorie créée : {name}"))

        products_data = [
            {
                "name": "PC Portable Pro 15",
                "category": "Ordinateurs",
                "price": 450000,
                "stock": 10,
                "description": "Intel Core i7, 16 Go RAM, SSD 512 Go NVMe, écran Full HD.",
                "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=500&q=80",
            },
            {
                "name": "Unité Centrale Gamer",
                "category": "Ordinateurs",
                "price": 650000,
                "stock": 5,
                "description": "AMD Ryzen 7, RTX 4060, 32 Go RAM, Watercooling RGB.",
                "image_url": "https://images.unsplash.com/photo-1587202372775-e229f172b9d7?w=500&q=80",
            },
            {
                "name": "SSD NVMe M.2 1 To",
                "category": "Composants",
                "price": 55000,
                "stock": 30,
                "description": "Vitesse de lecture jusqu'à 3500 Mo/s, format M.2 PCIe.",
                "image_url": "https://images.unsplash.com/photo-1597872200969-2b65d56bd16b?w=500&q=80",
            },
            {
                "name": "Barrette RAM DDR4 16 Go",
                "category": "Composants",
                "price": 28000,
                "stock": 25,
                "description": "3200 MHz CL16, dissipateur thermique en aluminium.",
                "image_url": "https://images.unsplash.com/photo-1562976540-1502c2145186?w=500&q=80",
            },
            {
                "name": "Souris Ergonomique Sans Fil",
                "category": "Périphériques",
                "price": 18000,
                "stock": 40,
                "description": "Capteur optique 4000 DPI, batterie longue durée.",
                "image_url": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=500&q=80",
            },
            {
                "name": "Clavier Mécanique RGB",
                "category": "Périphériques",
                "price": 35000,
                "stock": 15,
                "description": "Switches Red, rétroéclairage touche par touche, châssis alu.",
                "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=500&q=80",
            },
            {
                "name": "Écran 27\" Full HD 144Hz",
                "category": "Périphériques",
                "price": 120000,
                "stock": 8,
                "description": "Dalle IPS, temps de réponse 1ms, FreeSync / G-Sync Compatible.",
                "image_url": "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=500&q=80",
            },
            {
                "name": "Routeur Wi-Fi 6 Gigabit",
                "category": "Réseau",
                "price": 42000,
                "stock": 12,
                "description": "Bi-bande AX1800, 4 antennes externes, ports Gigabit Ethernet.",
                "image_url": "https://images.unsplash.com/photo-1544197150-b99a580bb7a8?w=500&q=80",
            },
            {
                "name": "Switch Réseau 8 Ports Gigabit",
                "category": "Réseau",
                "price": 18000,
                "stock": 20,
                "description": "Switch non administrable, boîtier métallique, Plug & Play.",
                "image_url": "https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=500&q=80",
            },
        ]

        for data in products_data:
            image_url = data.pop("image_url")

            product, _ = Product.objects.get_or_create(
                name=data["name"],
                defaults={
                    "category": categories[data["category"]],
                    "price": data["price"],
                    "stock": data["stock"],
                    "description": data["description"],
                },
            )

            try:
                req = urllib.request.Request(
                    image_url, headers={"User-Agent": "Mozilla/5.0"}
                )
                image_content = urllib.request.urlopen(req).read()

                clean_name = product.name.lower().replace(" ", "_").replace("'", "").replace('"', "")
                filename = f"{clean_name}.jpg"

                product.image.save(filename, ContentFile(image_content), save=True)
                self.stdout.write(
                    self.style.SUCCESS(f"Produit créé avec image : {product.name}")
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(
                        f"Erreur téléchargement image pour {product.name}: {e}"
                    )
                )

        self.stdout.write(
            self.style.SUCCESS("Catalogue informatique généré avec succès !")
        )