# Camera grammar

Reel ka asli pattern: **hold, tez move, hold**. Move ka kaam dikhana nahi, agli duniya tak pahunchana hai. Zyada time holds ko milta hai.

## 1. Camera ko orbit ki tarah socho

Position keyframe karne ke bajay chaar sawal: kis cheez ko dekh raha hoon (`target`), kitni door (`dist`), kis side se (`yaw`), kitna upar se (`pitch`). Isse subject frame mein hi rehta hai, chahe camera kitna bhi tez ho.

## 2. Hold kabhi dead nahi hota

1-2.5 second ke hold mein bhi camera 5-10% aage creep karta hai, ya kuch degree ghoomta hai. Poora ruk gaya to agla whip jhatka lagega.

## 3. Speed curve hi feel hai

| Curve | Feel | Kahan |
|---|---|---|
| `dive` | der se speed, naram landing | duniya ke andar girna |
| `whip` | shaant, dhamaka, shaant | jagah badalna |
| `slam` | speed badhti jaaye, ruke nahi | surface mein ghusna |
| `snap` | turant bahar, lamba settle | surface se nikalna |
| `smooth` | dono taraf naram | crane, orbit |

`slam` ke baad `snap` lagane se do alag scene ek hi move lagte hain: speed cut ke dono taraf barabar mehsoos hoti hai.

## 4. Distance ko multiply karo, add nahi

88 se 7 tak seedha interpolate karoge to aakhir mein subject achanak phat kar bada hota hai. Kit `log(dist)` interpolate karta hai, isliye zoom barabar lagta hai.

## 5. Swap chhupane ke teen tareeke

- **Surface:** kapde ya deewar mein push, frame bhar jaaye, scene badlo, usi texture se bahar.
- **Wipe:** koi cheez lens ke saamne se guzre: khamba, gaadi, panna.
- **Blur:** whip ke sabse tez hisse mein.

Swap 1-2 frame ka hota hai. Demo mein `tests/` check karta hai ki us waqt sail frame ko dhake hue hai.

## 6. Follow mein thodi der

Camera ka yaw subject ke mudne ke 0.3-0.4 second baad mudta hai. Bina delay ke camera subject se chipka lagta hai.

## 7. Tez move mein lens chauda karo

Move ke beech FOV 10-14 degree badhao aur wapas lao (`fov_kick`), motion blur ke saath. Ye is kit ka choice hai; reel mein exact lens values bahar se pata nahi chalti.

## 8. Axis badalte raho

Lagatar do moves ek hi direction mein mat karo. Aage, upar, seedha neeche, side, phir aage. Plan view (`pitch` 85+) do eye-level shots ke beech ka sabse saaf reset hai.

## 9. Loop band karo

Aakhri pose wahi rakho jo pehla tha. Roll aur yaw 360 par khatam ho sakte hain, picture wahi rahegi.
