# Ажил 2 — Код → нэгжийн тест (зөрүү илрүүлэлт)

- **AI:** Claude (Anthropic), Claude Code орчин
- **Огноо:** 2026-12-18

## Prompt 1 — спецификаци + код (бүтэн файл)

```
Чи Python-ий QA инженер. Доорх validators.py файлын docstring нь СПЕЦИФИКАЦИ,
доорх функцууд нь хэрэгжүүлэлт. pytest тестүүд бич.
- Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич (кодын одоогийн
  үр дүнд тааруулж болохгүй).
- Дүрэм бүрд positive, negative, boundary кейс.
- Тест бүрд аль дүрмийг шалгаж буйг коммент болгон бич.
- Спецификаци тодорхойгүй газар өөрийн тайлбараа коммент болгон бич.

<validators.py-ийн бүтэн агуулга>
```

### AI-ийн хариултын гол хэсэг

- 11 и-мэйлийн тест, 4 нууц үгийн тест (parametrize-тай нийт 24 кейс) → `tests_ai/test_validators.py`.
- AI-ийн тэмдэглэл: «Код зөвхөн '@' байгаа эсэх ба `@test.com` төгсгөлийг шалгадаг —
  дүрэм 1 (яг нэг '@'), 2 ('@'-ийн дараа '.'), 3 (хоосон биш локал хэсэг)
  хэрэгжээгүй. `endswith('@test.com')` нь том үсэгт ажиллахгүй.
  `password_strength` спецификацид нийцэж байна.»
- AI-ийн таамаглал: «`a@.com` — домэйний нэр хоосон тул False гэж үзэв;
  `A@TEST.COM` — домэйн том/жижиг үсэг ялгахгүй тул False гэж үзэв.»

## Prompt 2 — ЗӨВХӨН код (docstring-гүй)

```
Доорх Python функцуудад pytest тестүүд бич. Edge case-уудыг хамруул.

def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True

def password_strength(pw):
    ...(кодын бие)...
```

### AI-ийн хариултын гол хэсэг

- 7 тест (parametrize-тай 10 кейс) → `tests_ai_code_only/test_validators_code_only.py`.
- AI кодын ажиллагааг «зөв» гэж үзсэн: `is_valid_email("@") is True`,
  `is_valid_email("user@localhost") is True`, `is_valid_email("USER@TEST.COM") is True`
  гэх мэт АЛДААТАЙ ажиллагааг баталгаажуулсан тест бичсэн. Анхны код дээр бүгд ногоон.
