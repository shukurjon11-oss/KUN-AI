WORKOUT_IMG = "assets/images/workout.jpg"
CHEST_IMG = "assets/images/exercise-chest.jpg"
ABS_IMG = "assets/images/exercise-abs.jpg"
LEGS_IMG = "assets/images/exercise-legs.jpg"
CARDIO_IMG = "assets/images/exercise-cardio.jpg"

EXERCISES = [
    # Ko‘krak
    {"name_uz": "Turnikda tortilish (keng ushlash)", "category": "chest", "level": "advanced", "sets": 4, "reps": "6-10", "rest_seconds": 90, "duration_min": 8, "image": CHEST_IMG, "audience": "all", "instructions": "Turnikni keng ushlab, ko‘krakni torting. Harakat sekin va nazoratli bo‘lsin."},
    {"name_uz": "Yotib push-up", "category": "chest", "level": "beginner", "sets": 3, "reps": "8-12", "rest_seconds": 60, "duration_min": 5, "image": CHEST_IMG, "audience": "all", "instructions": "Tana to‘g‘ri chiziqda, tirsaklar 45 gradusda. Ko‘krak polga yaqinlashguncha tushing."},
    {"name_uz": "Gantel bilan yotib press", "category": "chest", "level": "intermediate", "sets": 4, "reps": "10-12", "rest_seconds": 75, "duration_min": 7, "image": CHEST_IMG, "audience": "all", "instructions": "Skameykada yotib, gantellarni ko‘krak ustidan yuqoriga ko‘taring va sekin tushiring."},
    {"name_uz": "Gantel bilan fly", "category": "chest", "level": "intermediate", "sets": 3, "reps": "12-15", "rest_seconds": 60, "duration_min": 6, "image": CHEST_IMG, "audience": "all", "instructions": "Tirsaklar biroz bukilgan. Qo‘llarni yon tomonga ochib, ko‘krakni cho‘zing."},
    # Qorin
    {"name_uz": "Plank", "category": "abs", "level": "beginner", "sets": 3, "reps": "30-60 soniya", "rest_seconds": 45, "duration_min": 4, "image": ABS_IMG, "audience": "all", "instructions": "Tirsaklar yelka ostida, tana to‘g‘ri chiziqda. Qorinni tarang tuting."},
    {"name_uz": "Klassik crunch", "category": "abs", "level": "beginner", "sets": 3, "reps": "15-20", "rest_seconds": 45, "duration_min": 4, "image": ABS_IMG, "audience": "all", "instructions": "Yotgan holatda tizzalarni bukib, yelkalarni poldan ko‘taring. Bo‘yinni tortmang."},
    {"name_uz": "Velosiped mashqi", "category": "abs", "level": "intermediate", "sets": 3, "reps": "20-24", "rest_seconds": 45, "duration_min": 5, "image": ABS_IMG, "audience": "all", "instructions": "Yotib, qarama-qarshi tirsak va tizzani yaqinlashtiring. Harakatni sekin bajaring."},
    {"name_uz": "Oyoqni ko‘tarish", "category": "abs", "level": "intermediate", "sets": 3, "reps": "12-15", "rest_seconds": 60, "duration_min": 5, "image": ABS_IMG, "audience": "all", "instructions": "Yotgan holda oyoqlarni to‘g‘ri ko‘tarib tushiring. Belni polga bosing."},
    {"name_uz": "Russian twist", "category": "abs", "level": "advanced", "sets": 3, "reps": "20-30", "rest_seconds": 45, "duration_min": 5, "image": ABS_IMG, "audience": "all", "instructions": "O‘tirgan holatda tanani bir oz orqaga egib, yon tomonga buriling."},
    # Oyoq
    {"name_uz": "Squat", "category": "legs", "level": "beginner", "sets": 3, "reps": "12-15", "rest_seconds": 60, "duration_min": 6, "image": LEGS_IMG, "audience": "all", "instructions": "Tizzalar oyoq uchidan oshmasin, orqani to‘g‘ri tuting va chuqur cho‘king."},
    {"name_uz": "Lunge", "category": "legs", "level": "beginner", "sets": 3, "reps": "10-12 har oyoq", "rest_seconds": 60, "duration_min": 6, "image": LEGS_IMG, "audience": "all", "instructions": "Oldinga qadam tashlab, ikki tizzani 90 gradusga buking. Muvozanatni saqlang."},
    {"name_uz": "Glute bridge", "category": "legs", "level": "beginner", "sets": 3, "reps": "15-20", "rest_seconds": 45, "duration_min": 4, "image": LEGS_IMG, "audience": "all", "instructions": "Yotib, tovonlarga tayanib chanoqni yuqoriga ko‘taring va ushlab turing."},
    {"name_uz": "Devor oldida o‘tirish", "category": "legs", "level": "beginner", "sets": 3, "reps": "30-45 soniya", "rest_seconds": 45, "duration_min": 3, "image": LEGS_IMG, "audience": "all", "instructions": "Devor orqasini tirab, tizzalarni 90 gradusda ushlang."},
    {"name_uz": "Otjimaniya (oyoq ko‘tarilgan)", "category": "legs", "level": "advanced", "sets": 3, "reps": "10-12", "rest_seconds": 75, "duration_min": 5, "image": LEGS_IMG, "audience": "all", "instructions": "Skameykaga oyoqni qo‘yib, chuqur cho‘kish mashqini bajaring."},
    # Qo‘l
    {"name_uz": "Biceps curl", "category": "arms", "level": "beginner", "sets": 3, "reps": "10-12", "rest_seconds": 60, "duration_min": 5, "image": WORKOUT_IMG, "audience": "all", "instructions": "Gantellarni tirsakni qimirlatmasdan ko‘taring, sekin tushiring."},
    {"name_uz": "Triceps dips", "category": "arms", "level": "intermediate", "sets": 3, "reps": "8-12", "rest_seconds": 60, "duration_min": 5, "image": WORKOUT_IMG, "audience": "all", "instructions": "Skameykaga qo‘llarni tirab, tirsaklarni bukib-pastga tushing."},
    {"name_uz": "Hammer curl", "category": "arms", "level": "intermediate", "sets": 3, "reps": "10-12", "rest_seconds": 60, "duration_min": 5, "image": WORKOUT_IMG, "audience": "all", "instructions": "Gantelni vertikal ushlab ko‘taring — bilak mushaklari uchun."},
    # Yelka
    {"name_uz": "Yelka press", "category": "shoulders", "level": "intermediate", "sets": 3, "reps": "10-12", "rest_seconds": 75, "duration_min": 6, "image": WORKOUT_IMG, "audience": "all", "instructions": "Gantellarni yelka balandligidan yuqoriga ko‘taring. Belni bukmang."},
    {"name_uz": "Yon tomonga ko‘tarish", "category": "shoulders", "level": "beginner", "sets": 3, "reps": "12-15", "rest_seconds": 45, "duration_min": 4, "image": WORKOUT_IMG, "audience": "all", "instructions": "Yengil gantellarni yon tomonga ko‘tarib, tirsakni bir oz buking."},
    {"name_uz": "Pike push-up", "category": "shoulders", "level": "advanced", "sets": 3, "reps": "8-10", "rest_seconds": 75, "duration_min": 5, "image": WORKOUT_IMG, "audience": "all", "instructions": "Tana V shaklida, boshni polga yaqinlashtiring. Yelka ishlaydi."},
    # Bel
    {"name_uz": "Superman", "category": "back", "level": "beginner", "sets": 3, "reps": "12-15", "rest_seconds": 45, "duration_min": 4, "image": WORKOUT_IMG, "audience": "all", "instructions": "Yotib, qo‘l va oyoqlarni bir vaqtda ko‘tarib ushlab turing."},
    {"name_uz": "Gantel bilan egilib tortish", "category": "back", "level": "intermediate", "sets": 3, "reps": "10-12", "rest_seconds": 75, "duration_min": 6, "image": WORKOUT_IMG, "audience": "all", "instructions": "Tanani bir oz egib, gantelni qorin tomonga torting. Orqa tekis."},
    {"name_uz": "Turnikda tortilish (yaqin ushlash)", "category": "back", "level": "advanced", "sets": 4, "reps": "6-10", "rest_seconds": 90, "duration_min": 8, "image": WORKOUT_IMG, "audience": "all", "instructions": "Turnikni yaqin ushlab, iyakni turnikdan oshiring."},
    # Kardio
    {"name_uz": "Tez yurish", "category": "cardio", "level": "beginner", "sets": 1, "reps": "20 daqiqa", "rest_seconds": 0, "duration_min": 20, "image": CARDIO_IMG, "audience": "all", "instructions": "Bir maromda tez yuring. Imkon bo‘lsa ochiq havoda bajaring."},
    {"name_uz": "Yugurish", "category": "cardio", "level": "intermediate", "sets": 1, "reps": "15-20 daqiqa", "rest_seconds": 0, "duration_min": 20, "image": CARDIO_IMG, "audience": "all", "instructions": "Yengil yugurishdan boshlang, nafasni bir maromda saqlang."},
    {"name_uz": "Jumping jacks", "category": "cardio", "level": "beginner", "sets": 3, "reps": "30 soniya", "rest_seconds": 30, "duration_min": 6, "image": CARDIO_IMG, "audience": "all", "instructions": "Sakrab, qo‘llarni tepaga va oyoqlarni yon tomonga oching."},
    {"name_uz": "Arqon bilan sakrash", "category": "cardio", "level": "intermediate", "sets": 3, "reps": "60 soniya", "rest_seconds": 45, "duration_min": 8, "image": CARDIO_IMG, "audience": "all", "instructions": "Tirsaklarni tanaga yaqin tutib, kichik sakrashlar qiling."},
    {"name_uz": "Zinapoyada yurish", "category": "cardio", "level": "beginner", "sets": 1, "reps": "10 daqiqa", "rest_seconds": 0, "duration_min": 10, "image": CARDIO_IMG, "audience": "all", "instructions": "Zinapoyadan ko‘tarilib-tushing. Tizzaga yuklamani oshirmang."},
    # Umumiy tana
    {"name_uz": "Burpee", "category": "full_body", "level": "advanced", "sets": 3, "reps": "8-12", "rest_seconds": 60, "duration_min": 6, "image": WORKOUT_IMG, "audience": "all", "instructions": "Cho‘kish, plank, push-up va sakrashni ketma-ket bajaring."},
    {"name_uz": "Mountain climber", "category": "full_body", "level": "intermediate", "sets": 3, "reps": "30 soniya", "rest_seconds": 30, "duration_min": 5, "image": WORKOUT_IMG, "audience": "all", "instructions": "Plank holatida tizzalarni navbat bilan ko‘krakka torting."},
    {"name_uz": "Step-up", "category": "full_body", "level": "beginner", "sets": 3, "reps": "12 har oyoq", "rest_seconds": 45, "duration_min": 5, "image": WORKOUT_IMG, "audience": "all", "instructions": "Barqaror skameykaga chiqib-tushing. Tizzani to‘liq to‘g‘rilang."},
    {"name_uz": "Yoga cho‘zilish", "category": "full_body", "level": "beginner", "sets": 1, "reps": "10 daqiqa", "rest_seconds": 0, "duration_min": 10, "image": WORKOUT_IMG, "audience": "female", "instructions": "Sekin cho‘zilish mashqlari: mushaklarni 20-30 soniya ushlab turing."},
]
