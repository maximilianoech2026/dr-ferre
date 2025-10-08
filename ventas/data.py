from __future__ import annotations

REGIONES_COMUNAS = {
    "Arica y Parinacota": ["Arica", "Camarones", "Putre", "General Lagos"],
    "Tarapaca": ["Iquique", "Alto Hospicio", "Pozo Almonte", "Camina", "Colchane"],
    "Antofagasta": ["Antofagasta", "Mejillones", "Calama", "San Pedro de Atacama", "Tocopilla"],
    "Atacama": ["Copiapo", "Caldera", "Vallenar", "Chanaral", "Tierra Amarilla"],
    "Coquimbo": ["La Serena", "Coquimbo", "Ovalle", "Illapel", "Vicuna"],
    "Valparaiso": ["Valparaiso", "Vina del Mar", "Quilpue", "San Antonio", "Los Andes"],
    "Metropolitana de Santiago": ["Santiago", "Puente Alto", "Maipu", "La Florida", "Las Condes", "San Bernardo"],
    "Libertador General Bernardo O'Higgins": ["Rancagua", "Machali", "San Fernando", "Santa Cruz", "Rengo"],
    "Maule": ["Talca", "Curico", "Linares", "Cauquenes", "Constitucion"],
    "Nuble": ["Chillan", "San Carlos", "Bulnes", "Coihueco", "Quirihue"],
    "Biobio": ["Concepcion", "Los Angeles", "Coronel", "Talcahuano", "Arauco"],
    "La Araucania": ["Temuco", "Padre Las Casas", "Villarrica", "Angol", "Nueva Imperial"],
    "Los Rios": ["Valdivia", "La Union", "Rio Bueno", "Panguipulli", "Paillaco"],
    "Los Lagos": ["Puerto Montt", "Puerto Varas", "Osorno", "Castro", "Ancud"],
    "Aysen del General Carlos Ibanez del Campo": ["Coyhaique", "Puerto Aysen", "Chile Chico", "Cochrane"],
    "Magallanes y de la Antartica Chilena": ["Punta Arenas", "Puerto Natales", "Porvenir", "Cabo de Hornos"],
}

REGION_CHOICES = [(region, region) for region in REGIONES_COMUNAS.keys()]
