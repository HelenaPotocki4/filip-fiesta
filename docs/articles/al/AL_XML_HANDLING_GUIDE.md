# AL XML Handling Guide

**Category**: ⭐ Best Practices
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, XML, XmlDocument, XmlElement, XmlNode, XmlNodeList, XmlNamespaceManager, XPath, InStream, OutStream, parsing, serialization
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

AL's XML types (`XmlDocument`, `XmlElement`, `XmlNode`, `XmlNodeList`, `XmlNamespaceManager`) provide full XML parsing, building, and XPath querying. All XML types are reference types available from runtime 1.0.

______________________________________________________________________

## Type Inventory

| Type                  | Purpose                                  |
| --------------------- | ---------------------------------------- |
| `XmlDocument`         | Root document container                  |
| `XmlElement`          | An element node (`<tag>`)                |
| `XmlNode`             | Generic node (result of XPath queries)   |
| `XmlNodeList`         | List of nodes from `SelectNodes`         |
| `XmlAttribute`        | A single attribute (`name="value"`)      |
| `XmlNamespaceManager` | Namespace prefix → URI mapping for XPath |
| `XmlDeclaration`      | `<?xml version="1.0"?>` declaration      |
| `XmlText`             | Text content node                        |
| `XmlReadOptions`      | Parsing options                          |
| `XmlWriteOptions`     | Serialization options                    |

______________________________________________________________________

## Creating an XML Document

`XmlDocument.Create()` and `XmlElement.Create()` are **static** — call them on the type, not an instance.

```al
procedure BuildXmlDocument(): Text
var
    Doc: XmlDocument;
    Root: XmlElement;
    Customer: XmlElement;
    Result: Text;
begin
    Root := XmlElement.Create('Customers');

    Customer := XmlElement.Create('Customer');
    Customer.SetAttribute('id', '1001');
    Customer.Add(XmlElement.Create('Name', 'Contoso Ltd'));
    Customer.Add(XmlElement.Create('City', 'Seattle'));
    Customer.Add(XmlElement.Create('Balance', Format(12500.00)));

    Root.Add(Customer);
    Doc := XmlDocument.Create(Root);
    Doc.WriteTo(Result);
    exit(Result);
end;
```

### With XML Declaration

```al
var
    Doc: XmlDocument;
    Decl: XmlDeclaration;
    Root: XmlElement;
begin
    Decl := XmlDeclaration.Create('1.0', 'UTF-8', 'yes');
    Root := XmlElement.Create('Customers');
    Doc := XmlDocument.Create();
    Doc.SetDeclaration(Decl);
    Doc.Add(Root);
end;
```

______________________________________________________________________

## Parsing XML from Text

`XmlDocument.ReadFrom` is a static method that creates the document from a string.

```al
procedure ParseXmlString(XmlText: Text): XmlDocument
var
    Doc: XmlDocument;
begin
    if not XmlDocument.ReadFrom(XmlText, Doc) then
        Error('XML parse failed. Input: %1', CopyStr(XmlText, 1, 200));
    exit(Doc);
end;
```

### From InStream (TempBlob / file)

```al
procedure ParseXmlStream(var TempBlob: Codeunit "Temp Blob"): XmlDocument
var
    Doc: XmlDocument;
    Stream: InStream;
begin
    TempBlob.CreateInStream(Stream, TextEncoding::UTF8);
    if not XmlDocument.ReadFrom(Stream, Doc) then
        Error('XML parse failed');
    exit(Doc);
end;
```

______________________________________________________________________

## Reading Values

### Navigate to Root

```al
var
    Doc: XmlDocument;
    Root: XmlElement;
begin
    XmlDocument.ReadFrom(XmlText, Doc);
    Doc.GetRoot(Root);
    Message('Root element: %1', Root.LocalName());
end;
```

### `SelectSingleNode` — XPath

```al
var
    Doc: XmlDocument;
    Root: XmlElement;
    Node: XmlNode;
begin
    XmlDocument.ReadFrom(XmlText, Doc);
    Doc.GetRoot(Root);

    if Root.SelectSingleNode('//Customer/Name', Node) then
        Message('Name: %1', Node.AsXmlElement().InnerText())
    else
        Message('No Customer/Name found');
end;
```

`SelectSingleNode` returns `false` if no node matches. Omitting the return value causes a runtime error on no-match.

### `SelectNodes` — XPath (multiple)

```al
var
    NodeList: XmlNodeList;
    Node: XmlNode;
begin
    Root.SelectNodes('//Customer', NodeList);
    foreach Node in NodeList do begin
        Element := Node.AsXmlElement();
        Message('Customer: %1, City: %2',
            Element.SelectSingleNode('Name', NameNode) ? NameNode.AsXmlElement().InnerText() : '',
            Element.SelectSingleNode('City', CityNode) ? CityNode.AsXmlElement().InnerText() : '');
    end;
end;
```

### Reading an Attribute

```al
if Root.SelectSingleNode('//Customer[@id=''1001'']', Node) then begin
    Element := Node.AsXmlElement();
    // Read attribute value via the attributes collection
    Attrs := Element.Attributes();
    // Iterate or access specific attribute
end;
```

### `GetChildElements` — Without XPath

```al
// All direct child elements
Children := Root.GetChildElements();
foreach Node in Children do begin
    Element := Node.AsXmlElement();
    Process(Element.LocalName(), Element.InnerText());
end;

// Children with specific name
Customers := Root.GetChildElements('Customer');
```

______________________________________________________________________

## XML with Namespaces

XPath on namespaced XML **requires** an `XmlNamespaceManager`. XPath without it cannot use namespace prefixes.

```al
procedure ReadNamespacedXml(XmlText: Text)
var
    Doc: XmlDocument;
    Root: XmlElement;
    NsMgr: XmlNamespaceManager;
    NameTable: XmlNameTable;
    NodeList: XmlNodeList;
    Node: XmlNode;
begin
    XmlDocument.ReadFrom(XmlText, Doc);
    Doc.GetRoot(Root);

    NameTable := Doc.NameTable();
    NsMgr.NameTable(NameTable);
    NsMgr.AddNamespace('soap', 'http://schemas.xmlsoap.org/soap/envelope/');
    NsMgr.AddNamespace('bc', 'urn:microsoft-dynamics-schemas/codeunit/Customer');

    if Root.SelectNodes('//bc:Customer', NsMgr, NodeList) then
        foreach Node in NodeList do
            Process(Node.AsXmlElement().InnerText());
end;
```

______________________________________________________________________

## Writing XML to Text / Stream

```al
// To Text
Doc.WriteTo(ResultText);

// To OutStream (e.g., TempBlob)
TempBlob.CreateOutStream(Stream, TextEncoding::UTF8);
Doc.WriteTo(Stream);

// With indentation via XmlWriteOptions
var
    Options: XmlWriteOptions;
begin
    Options.PreserveWhitespace := false;
    Doc.WriteTo(Options, ResultText);
end;
```

______________________________________________________________________

## Element Operations Reference

| Method                              | Description                                 |
| ----------------------------------- | ------------------------------------------- |
| `Element.LocalName()`               | Tag name without namespace prefix           |
| `Element.Name()`                    | Fully qualified name (with prefix)          |
| `Element.NamespaceUri()`            | Namespace URI                               |
| `Element.InnerText()`               | Text content of element and all descendants |
| `Element.InnerXml()`                | Markup of child nodes only                  |
| `Element.IsEmpty()`                 | True if no child nodes                      |
| `Element.HasAttributes()`           | True if has one or more attributes          |
| `Element.SetAttribute(name, value)` | Set or replace an attribute                 |
| `Element.RemoveAttribute(name)`     | Remove an attribute                         |
| `Element.Add(content)`              | Append a child                              |
| `Element.AddFirst(content)`         | Prepend a child                             |
| `Element.Remove()`                  | Remove element from parent                  |
| `Element.AsXmlNode()`               | Convert to generic XmlNode                  |

______________________________________________________________________

## Key Rules

| Rule                            | Detail                                                                             |
| ------------------------------- | ---------------------------------------------------------------------------------- |
| Static constructors             | `XmlDocument.Create()` and `XmlElement.Create()` are static — call on the type     |
| `ReadFrom` is static            | `XmlDocument.ReadFrom(text, doc)` — not called on an instance                      |
| `SelectSingleNode` returns bool | Omitting return value = runtime error on no-match                                  |
| Namespaced XPath                | Must pass `XmlNamespaceManager`; XPath without it cannot use prefixes              |
| `XmlNode` casting               | Call `.AsXmlElement()`, `.AsXmlText()` etc. to get typed access from XPath results |
| `InnerText` vs `InnerXml`       | `InnerText` = concatenated text content; `InnerXml` = child markup                 |
