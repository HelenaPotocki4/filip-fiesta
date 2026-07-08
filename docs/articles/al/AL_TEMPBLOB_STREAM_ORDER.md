# AL TempBlob: Stream Creation Order Doesn't Matter

**Doc Type**: AL Language

## The Misconception

Agents may assume `CreateOutStream` must be called before `CreateInStream` because "you need to write before you can read." This is **wrong** for BC's TempBlob.

## How TempBlob Actually Works

`TempBlob` uses a single internal BLOB buffer. Both `CreateOutStream` and `CreateInStream` return handles to the **same** buffer. The order of creation is irrelevant — what matters is that you **write** before you **read**.

```al
// ✅ BOTH are valid:

// Order A
TempBlob.CreateInStream(InStr, TextEncoding::Utf8);
TempBlob.CreateOutStream(OutStr, TextEncoding::Utf8);
XMLDoc.WriteTo(OutStr);       // Write first
Content.WriteFrom(InStr);     // Read second

// Order B
TempBlob.CreateOutStream(OutStr, TextEncoding::Utf8);
XMLDoc.WriteTo(OutStr);
TempBlob.CreateInStream(InStr, TextEncoding::Utf8);
Content.WriteFrom(InStr);
```

## Key Rule

**Creation order** = irrelevant.\
**Usage order** = write before read (always).

## Common Use Case

Converting XmlDocument to HttpContent via stream (avoids Text size limits):

```al
var
    TempBlob: Codeunit "Temp Blob";
    OutStr: OutStream;
    InStr: InStream;
begin
    TempBlob.CreateInStream(InStr, TextEncoding::Utf8);
    TempBlob.CreateOutStream(OutStr, TextEncoding::Utf8);
    XMLDoc.WriteTo(XMLWriteOpt, OutStr);
    Content.WriteFrom(InStr);
end;
```
