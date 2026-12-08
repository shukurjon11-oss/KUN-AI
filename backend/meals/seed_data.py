"""Reference values per 100 g (approximate, standard nutrition tables).

These values power manual entry and are shown with a "taxminiy" disclaimer.
"""
FOODS = [
    # Milliy taomlar
    {"name_uz": "Osh (palov)", "category": "national", "calories_per_100g": 245, "protein_per_100g": 6.5, "fat_per_100g": 9.5, "carbs_per_100g": 31, "default_serving_g": 300, "aliases": "palov, osh, plov"},
    {"name_uz": "Somsa (go‘shtli)", "category": "national", "calories_per_100g": 280, "protein_per_100g": 8.0, "fat_per_100g": 14.0, "carbs_per_100g": 30, "default_serving_g": 150, "aliases": "somsa, samsa"},
    {"name_uz": "Lagman", "category": "national", "calories_per_100g": 190, "protein_per_100g": 7.0, "fat_per_100g": 7.0, "carbs_per_100g": 25, "default_serving_g": 350, "aliases": "lagmon"},
    {"name_uz": "Manti", "category": "national", "calories_per_100g": 210, "protein_per_100g": 8.0, "fat_per_100g": 9.0, "carbs_per_100g": 24, "default_serving_g": 250, "aliases": "manti, manty"},
    {"name_uz": "Norin", "category": "national", "calories_per_100g": 200, "protein_per_100g": 8.0, "fat_per_100g": 8.0, "carbs_per_100g": 24, "default_serving_g": 250, "aliases": "norin"},
    {"name_uz": "Shashlik (mol go‘shti)", "category": "national", "calories_per_100g": 260, "protein_per_100g": 25.0, "fat_per_100g": 17.0, "carbs_per_100g": 2.0, "default_serving_g": 150, "aliases": "shashlik, kabob"},
    {"name_uz": "Xonim", "category": "national", "calories_per_100g": 180, "protein_per_100g": 4.0, "fat_per_100g": 6.0, "carbs_per_100g": 28, "default_serving_g": 200, "aliases": "xonim"},
    {"name_uz": "Lavash (tovuqli)", "category": "national", "calories_per_100g": 215, "protein_per_100g": 12.0, "fat_per_100g": 8.0, "carbs_per_100g": 24, "default_serving_g": 250, "aliases": "lavash, donar"},
    # Oqsil
    {"name_uz": "Tovuq go‘shti (pishirilgan)", "category": "protein", "calories_per_100g": 165, "protein_per_100g": 31.0, "fat_per_100g": 3.6, "carbs_per_100g": 0, "default_serving_g": 150, "aliases": "tovuq, chicken"},
    {"name_uz": "Mol go‘shti (pishirilgan)", "category": "protein", "calories_per_100g": 217, "protein_per_100g": 26.0, "fat_per_100g": 11.0, "carbs_per_100g": 0, "default_serving_g": 150, "aliases": "mol, beef"},
    {"name_uz": "Baliq (qovurilgan)", "category": "protein", "calories_per_100g": 200, "protein_per_100g": 22.0, "fat_per_100g": 11.0, "carbs_per_100g": 0, "default_serving_g": 150, "aliases": "baliq, fish"},
    {"name_uz": "Tuxum (qaynatilgan)", "category": "protein", "calories_per_100g": 143, "protein_per_100g": 12.6, "fat_per_100g": 9.5, "carbs_per_100g": 1.1, "default_serving_g": 60, "aliases": "tuxum, egg"},
    {"name_uz": "Tvorog (5%)", "category": "dairy", "calories_per_100g": 121, "protein_per_100g": 17.0, "fat_per_100g": 5.0, "carbs_per_100g": 3.0, "default_serving_g": 150, "aliases": "tvorog"},
    {"name_uz": "Pishloq", "category": "dairy", "calories_per_100g": 350, "protein_per_100g": 25.0, "fat_per_100g": 27.0, "carbs_per_100g": 2.0, "default_serving_g": 40, "aliases": "pishloq, cheese"},
    {"name_uz": "Protein kokteyli", "category": "protein", "calories_per_100g": 120, "protein_per_100g": 24.0, "fat_per_100g": 1.5, "carbs_per_100g": 3.0, "default_serving_g": 300, "aliases": "protein, kokteyl"},
    # Don va yorma
    {"name_uz": "Guruch (pishirilgan)", "category": "grain", "calories_per_100g": 130, "protein_per_100g": 2.7, "fat_per_100g": 0.3, "carbs_per_100g": 28, "default_serving_g": 200, "aliases": "guruch, rice"},
    {"name_uz": "Non (o‘zbek)", "category": "grain", "calories_per_100g": 265, "protein_per_100g": 8.0, "fat_per_100g": 3.0, "carbs_per_100g": 51, "default_serving_g": 70, "aliases": "non, patir, bread"},
    {"name_uz": "Makaron (pishirilgan)", "category": "grain", "calories_per_100g": 131, "protein_per_100g": 5.0, "fat_per_100g": 1.1, "carbs_per_100g": 25, "default_serving_g": 200, "aliases": "makaron, pasta"},
    {"name_uz": "Kartoshka (qaynatilgan)", "category": "grain", "calories_per_100g": 87, "protein_per_100g": 1.9, "fat_per_100g": 0.1, "carbs_per_100g": 20, "default_serving_g": 200, "aliases": "kartoshka, potato"},
    {"name_uz": "Kartoshka (qovurilgan)", "category": "grain", "calories_per_100g": 312, "protein_per_100g": 3.4, "fat_per_100g": 15.0, "carbs_per_100g": 41, "default_serving_g": 150, "aliases": "fri, kartoshka fri"},
    {"name_uz": "Suli bo‘tqasi (suvda)", "category": "grain", "calories_per_100g": 88, "protein_per_100g": 3.0, "fat_per_100g": 1.7, "carbs_per_100g": 15, "default_serving_g": 250, "aliases": "suli, oatmeal"},
    {"name_uz": "Grechka (pishirilgan)", "category": "grain", "calories_per_100g": 92, "protein_per_100g": 3.4, "fat_per_100g": 0.6, "carbs_per_100g": 20, "default_serving_g": 200, "aliases": "grechka"},
    # Sut mahsulotlari
    {"name_uz": "Sut (3.2%)", "category": "dairy", "calories_per_100g": 61, "protein_per_100g": 3.2, "fat_per_100g": 3.2, "carbs_per_100g": 4.8, "default_serving_g": 250, "aliases": "sut, milk"},
    {"name_uz": "Yogurt (tabiiy)", "category": "dairy", "calories_per_100g": 61, "protein_per_100g": 3.5, "fat_per_100g": 3.3, "carbs_per_100g": 4.7, "default_serving_g": 150, "aliases": "yogurt, qatiq"},
    # Sabzavotlar
    {"name_uz": "Bodring", "category": "vegetable", "calories_per_100g": 15, "protein_per_100g": 0.7, "fat_per_100g": 0.1, "carbs_per_100g": 3.6, "default_serving_g": 100, "aliases": "bodring, cucumber"},
    {"name_uz": "Pomidor", "category": "vegetable", "calories_per_100g": 18, "protein_per_100g": 0.9, "fat_per_100g": 0.2, "carbs_per_100g": 3.9, "default_serving_g": 100, "aliases": "pomidor, tomato"},
    {"name_uz": "Sabzi", "category": "vegetable", "calories_per_100g": 41, "protein_per_100g": 0.9, "fat_per_100g": 0.2, "carbs_per_100g": 10, "default_serving_g": 100, "aliases": "sabzi, carrot"},
    {"name_uz": "Karam", "category": "vegetable", "calories_per_100g": 25, "protein_per_100g": 1.3, "fat_per_100g": 0.1, "carbs_per_100g": 6, "default_serving_g": 100, "aliases": "karam, cabbage"},
    {"name_uz": "Ismaloq", "category": "vegetable", "calories_per_100g": 23, "protein_per_100g": 2.9, "fat_per_100g": 0.4, "carbs_per_100g": 3.6, "default_serving_g": 100, "aliases": "ismaloq, spinach"},
    {"name_uz": "Brokkoli", "category": "vegetable", "calories_per_100g": 34, "protein_per_100g": 2.8, "fat_per_100g": 0.4, "carbs_per_100g": 7, "default_serving_g": 150, "aliases": "brokkoli, broccoli"},
    {"name_uz": "Avokado", "category": "vegetable", "calories_per_100g": 160, "protein_per_100g": 2.0, "fat_per_100g": 15.0, "carbs_per_100g": 9, "default_serving_g": 100, "aliases": "avokado, avocado"},
    # Mevalar
    {"name_uz": "Olma", "category": "fruit", "calories_per_100g": 52, "protein_per_100g": 0.3, "fat_per_100g": 0.2, "carbs_per_100g": 14, "default_serving_g": 180, "aliases": "olma, apple"},
    {"name_uz": "Banan", "category": "fruit", "calories_per_100g": 89, "protein_per_100g": 1.1, "fat_per_100g": 0.3, "carbs_per_100g": 23, "default_serving_g": 120, "aliases": "banan, banana"},
    {"name_uz": "Apelsin", "category": "fruit", "calories_per_100g": 47, "protein_per_100g": 0.9, "fat_per_100g": 0.1, "carbs_per_100g": 12, "default_serving_g": 180, "aliases": "apelsin, orange"},
    {"name_uz": "Uzum", "category": "fruit", "calories_per_100g": 69, "protein_per_100g": 0.7, "fat_per_100g": 0.2, "carbs_per_100g": 18, "default_serving_g": 150, "aliases": "uzum, grape"},
    {"name_uz": "Tarvuz", "category": "fruit", "calories_per_100g": 30, "protein_per_100g": 0.6, "fat_per_100g": 0.2, "carbs_per_100g": 8, "default_serving_g": 300, "aliases": "tarvuz, watermelon"},
    {"name_uz": "Qovun", "category": "fruit", "calories_per_100g": 34, "protein_per_100g": 0.8, "fat_per_100g": 0.2, "carbs_per_100g": 8, "default_serving_g": 250, "aliases": "qovun, melon"},
    # Yong‘oq va yog‘lar
    {"name_uz": "Yong‘oq (grek)", "category": "other", "calories_per_100g": 654, "protein_per_100g": 15.0, "fat_per_100g": 65.0, "carbs_per_100g": 14, "default_serving_g": 30, "aliases": "yong‘oq, walnut"},
    {"name_uz": "Bodom", "category": "other", "calories_per_100g": 579, "protein_per_100g": 21.0, "fat_per_100g": 50.0, "carbs_per_100g": 22, "default_serving_g": 30, "aliases": "bodom, almond"},
    {"name_uz": "O‘simlik yog‘i", "category": "other", "calories_per_100g": 884, "protein_per_100g": 0, "fat_per_100g": 100.0, "carbs_per_100g": 0, "default_serving_g": 10, "aliases": "yog‘, oil"},
    {"name_uz": "Sariyog‘", "category": "other", "calories_per_100g": 717, "protein_per_100g": 0.9, "fat_per_100g": 81.0, "carbs_per_100g": 0.1, "default_serving_g": 10, "aliases": "sariyog‘, butter"},
    {"name_uz": "Asal", "category": "other", "calories_per_100g": 304, "protein_per_100g": 0.3, "fat_per_100g": 0, "carbs_per_100g": 82, "default_serving_g": 20, "aliases": "asal, honey"},
    # Ichimliklar
    {"name_uz": "Suv", "category": "drink", "calories_per_100g": 0, "protein_per_100g": 0, "fat_per_100g": 0, "carbs_per_100g": 0, "default_serving_g": 250, "aliases": "suv, water"},
    {"name_uz": "Ko‘k choy (shakarsiz)", "category": "drink", "calories_per_100g": 1, "protein_per_100g": 0, "fat_per_100g": 0, "carbs_per_100g": 0.2, "default_serving_g": 200, "aliases": "choy, tea"},
    {"name_uz": "Qahva (shakarsiz)", "category": "drink", "calories_per_100g": 2, "protein_per_100g": 0.3, "fat_per_100g": 0, "carbs_per_100g": 0, "default_serving_g": 200, "aliases": "qahva, coffee"},
    {"name_uz": "Gazlangan ichimlik", "category": "drink", "calories_per_100g": 42, "protein_per_100g": 0, "fat_per_100g": 0, "carbs_per_100g": 10.6, "default_serving_g": 330, "aliases": "kola, coca cola, fanta"},
    {"name_uz": "Shokolad (sutli)", "category": "other", "calories_per_100g": 535, "protein_per_100g": 7.6, "fat_per_100g": 30.0, "carbs_per_100g": 59, "default_serving_g": 30, "aliases": "shokolad, chocolate"},
]
