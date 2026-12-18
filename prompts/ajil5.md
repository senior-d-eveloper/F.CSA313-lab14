# Ажил 5б — AI-аар өгөгдлийн чанарын дүрэм гаргуулах

- **AI:** Claude (Anthropic), Claude Code орчин
- **Огноо:** 2026-12-18
- Өгөгдөл бүхэлдээ ЗОХИОМОЛ тул AI-д өгсөн.

## Prompt

```
Доорх өгөгдлийн толь (DATA_DICTIONARY.md) болон staff.csv-ийн эхний 10 мөрийг
уншаад өгөгдлийн чанарын шалгах дүрмүүдийн жагсаалт гарга. Дүрэм бүрийг
ISO/IEC 25012-ийн хэмжүүрт (Uniqueness, Completeness, Validity, Consistency,
Accuracy, Timeliness) хуваарил.

<DATA_DICTIONARY.md-ийн бүтэн агуулга>
<staff.csv: толгой + эхний 10 мөр>
```

## AI-ийн хариултын гол хэсэг (товчилсон)

| # | AI-ийн дүрэм | AI-ийн хэмжүүр |
|---|---|---|
| 1 | `staff_id` давтагдашгүй байх | Uniqueness |
| 2 | Бүх талбараараа ижил мөр байхгүй | Uniqueness |
| 3 | `email` давтагдашгүй байх | Uniqueness |
| 4 | Заавал талбарууд хоосон биш | Completeness |
| 5 | `-`, `0`, `мэдээлэл байхгүй` утгыг хоосон гэж үзэх | Completeness |
| 6 | `staff_id` = `S` + 5 орон | Validity |
| 7 | `email` нь `локал@домэйн.tld` хэлбэртэй | Validity |
| 8 | `ext_phone` 4 орон, `room` 3 орон + кирилл жижиг үсэг | Validity |
| 9 | `hire_date`, `updated_at` YYYY-MM-DD | Validity |
| 10 | `hire_date` ≤ 2026-09-01 | Validity |
| 11 | `hire_date` ≤ `updated_at` | Consistency |
| 12 | `updated_at` ирээдүйд байж болохгүй | Validity |
| 13 | `job_title`, `education` хяналттай жагсаалтад | Consistency |
| 14 | Овог/нэр зөвхөн кирилл, эхний үсэг том | Consistency |
| 15 | `unit_id` units.csv-д байх, `unit_name` таарах | Accuracy |
| 16 | `email`-ийн локал хэсэг нэртэй таарах (`tsolmon.z` ↔ Цолмон Золзаяа) | Accuracy |
| 17 | `updated_at` < 2024-09-01 бол хуучирсан | Timeliness |
| 18 | `room` давхардахгүй (нэг өрөөнд нэг ажилтан) | Uniqueness |

Харьцуулалтыг `README.md` → Ажил 5б-д.
