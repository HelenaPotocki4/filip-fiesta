# AL JSON Handling Guide

**Category**: ⭐ Best Practices
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, JSON, JsonObject, JsonArray, JsonToken, JsonValue, SelectToken, JPath, parsing, serialization, web services, integration
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

AL's four JSON types (`JsonObject`, `JsonArray`, `JsonToken`, `JsonValue`) are reference types available from runtime 1.0. They cover building, parsing, and navigating JSON for web service integration and data exchange.

______________________________________________________________________

## Type Hierarchy

```text
JsonToken          — generic container for any JSON value (null by default)
├── JsonObject     — JSON object {}  (empty object by default)
├── JsonArray      — JSON array []   (empty array by default, 0-based)
└── JsonValue      — JSON scalar     (null by default)
```

All four are **reference types** — assignment copies a pointer, not the data. Use `Clone()` for a deep copy.

______________________________________________________________________

## JsonObject

### Building

```al
procedure BuildCustomerPayload(CustomerNo: Code[20]; Name: Text; Amount: Decimal): Text
var
    Obj: JsonObject;
    Address: JsonObject;
    Tags: JsonArray;
    Result: Text;
begin
    Address.Add('street', '123 Main St');
    Address.Add('city', 'Seattle');

    Tags.Add('customer');
    Tags.Add('active');

    Obj.Add('customerNo', CustomerNo);
    Obj.Add('name', Name);
    Obj.Add('balance', Amount);
    Obj.Add('address', Address);
    Obj.Add('tags', Tags);

    Obj.WriteTo(Result);
    exit(Result);
end;
```

### Reading — `Get` + `AsValue()`

```al
procedure ReadCustomer(JsonText: Text): Text
var
    Obj: JsonObject;
    Token: JsonToken;
begin
    if not Obj.ReadFrom(JsonText) then
        Error('Invalid JSON');

    // Pattern: Get → AsValue() → AsX()
    if not Obj.Get('name', Token) then
        Error('Missing "name" field');

    exit(Token.AsValue().AsText());
end;
```

### Reading — Typed convenience methods (shorter)

```al
// Direct typed access — skips the Token/AsValue dance
Name    := Obj.GetText('name');
Amount  := Obj.GetDecimal('balance');
Active  := Obj.GetBoolean('isActive');
LineNo  := Obj.GetInteger('lineNumber');
Nested  := Obj.GetObject('address');
Arr     := Obj.GetArray('tags');
```

Optional second argument controls behavior on missing key:

- `Obj.GetText('x', true)` — throws on missing key (default)
- `Obj.GetText('x', false)` — returns default value if missing

### Checking existence

```al
if Obj.Contains('discountPct') then
    Discount := Obj.GetDecimal('discountPct');
```

### Replacing a property

```al
Obj.Replace('status', 'Processed');   // key must already exist
```

### Iterating all keys

```al
var
    Keys: List of [Text];
    Key: Text;
    Token: JsonToken;
begin
    Keys := Obj.Keys();
    foreach Key in Keys do begin
        Obj.Get(Key, Token);
        Message('%1 = %2', Key, Token);
    end;
end;
```

______________________________________________________________________

## JsonArray

**JsonArray is 0-based.**

### Building

```al
var
    Arr: JsonArray;
    Item: JsonObject;
    Result: Text;
begin
    Item.Add('id', 1);
    Item.Add('name', 'Widget');
    Arr.Add(Item);

    Clear(Item);                   // reset — Clear() reinitializes a JsonObject to empty
    Item.Add('id', 2);
    Item.Add('name', 'Gadget');
    Arr.Add(Item);

    Arr.WriteTo(Result);
end;
```

> **Note:** Because `JsonObject` is a reference type, adding `Item` to the array and then clearing/reassigning `Item` does NOT remove it from the array — the array holds a reference to the old object. To add multiple distinct objects, declare a fresh variable or call `JsonObject.Create()`.

### Iterating

```al
// for loop (0-based)
for i := 0 to Arr.Count() - 1 do begin
    Arr.Get(i, Token);
    Obj := Token.AsObject();
    Process(Obj.GetText('name'));
end;

// foreach (returns JsonToken)
foreach Token in Arr do begin
    Obj := Token.AsObject();
    Process(Obj.GetText('name'));
end;
```

### Typed get by index

```al
Name := Arr.GetText(0);
Amount := Arr.GetDecimal(2);
```

______________________________________________________________________

## SelectToken — JPath Navigation

`SelectToken` navigates nested JSON using JPath expressions. Returns `false` if no match (or throws if return value is omitted).

```al
var
    Root: JsonToken;
    Result: JsonToken;
begin
    Root.ReadFrom(ComplexJson);

    // Navigate nested path
    Root.SelectToken('$.company.address.city', Result);
    CityName := Result.AsValue().AsText();

    // Array index
    Root.SelectToken('$.orders[0].total', Result);
    FirstOrderTotal := Result.AsValue().AsDecimal();

    // Filter — single-quote strings in JPath
    Root.SelectToken('$.employees[?(@.department==''Engineering'')].name', Result);
end;
```

**Important:** JPath string literals must use **single quotes** (`'`), not double quotes.

For multiple matches, use `SelectTokens`:

```al
var
    Tokens: List of [JsonToken];
    Token: JsonToken;
begin
    Root.SelectTokens('$.orders[?(@.status==''Open'')].id', Tokens);
    foreach Token in Tokens do
        ProcessOrderId(Token.AsValue().AsInteger());
end;
```

______________________________________________________________________

## JsonToken and JsonValue

`JsonToken` is the generic type returned by `Get`, array iteration, and `SelectToken`. Cast to the specific type before using:

```al
Obj.Get('result', Token);

if Token.IsObject() then
    NestedObj := Token.AsObject()
else if Token.IsArray() then
    NestedArr := Token.AsArray()
else if Token.IsValue() then begin
    Val := Token.AsValue();
    if not Val.IsNull() then
        TextResult := Val.AsText();
end;
```

______________________________________________________________________

## Null Handling

```al
Obj.Get('optionalField', Token);
Val := Token.AsValue();

if Val.IsNull() then
    // field is JSON null
else
    TextResult := Val.AsText();
```

Uninitialized `JsonToken` and `JsonValue` are both JSON `null` by default.

______________________________________________________________________

## Round-Trip: Record → JSON → Record

```al
procedure RecordToJson(Cust: Record Customer): Text
var
    Obj: JsonObject;
    Result: Text;
begin
    Obj.Add('no', Cust."No.");
    Obj.Add('name', Cust.Name);
    Obj.Add('city', Cust.City);
    Obj.Add('creditLimit', Cust."Credit Limit (LCY)");
    Obj.WriteTo(Result);
    exit(Result);
end;

procedure JsonToRecord(JsonText: Text; var Cust: Record Customer)
var
    Obj: JsonObject;
begin
    Obj.ReadFrom(JsonText);
    Cust."No." := Obj.GetText('no');
    Cust.Name := Obj.GetText('name');
    Cust.City := Obj.GetText('city');
    Cust."Credit Limit (LCY)" := Obj.GetDecimal('creditLimit');
end;
```

______________________________________________________________________

## Key Rules

| Rule                              | Detail                                                                                    |
| --------------------------------- | ----------------------------------------------------------------------------------------- |
| Reference types                   | Assignment copies pointer; use `Clone()` for independent deep copy                        |
| JsonArray is 0-based              | `Arr.Get(0, ...)` for first element                                                       |
| Omit return value = throw         | If `Get`/`ReadFrom`/`SelectToken` return value is omitted, failure throws a runtime error |
| JPath single quotes               | String literals in JPath filters use `'` not `"`                                          |
| `SelectToken` — single match only | Throws if JPath matches 0 or >1 tokens; use `SelectTokens` for multi-match                |
| Null check before `AsX()`         | Call `Val.IsNull()` before `AsText()` etc. to avoid runtime errors                        |
| Typed Get methods                 | `GetText`, `GetDecimal`, etc. are shorter than `Get` + `AsValue()` + `AsX()`              |
