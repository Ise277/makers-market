# Practical task 2: research findings

## 1. Python `requests`

`requests` is a third-party Python library for acting as an HTTP client. A program can use it to call a website or web API without manually assembling sockets, headers, query strings, form bodies, or cookie handling. It supports the usual HTTP methods, including GET, POST, PUT, PATCH, and DELETE.

A typical call creates a `Response` object. The caller can inspect its status code and headers, read text or bytes, or decode a JSON body. Network work should include a timeout; otherwise a remote server that stops responding can leave the program waiting indefinitely. Calling `raise_for_status()` turns an unsuccessful HTTP response into an exception that the application can handle.

```python
import requests

try:
    response = requests.get(
        "https://api.example.com/products",
        params={"store": 4, "in_stock": "true"},
        headers={"Accept": "application/json"},
        timeout=10,
    )
    response.raise_for_status()
    products = response.json()
except requests.RequestException as error:
    print(f"The product service could not be reached: {error}")
else:
    for product in products:
        print(product["name"], product["price"])
```

For a POST request, `data=` sends form fields, while `json=` serializes a Python value as JSON and sets the corresponding content type. `files=` supports multipart uploads. `requests.Session()` is useful when several calls share cookies, authentication, headers, or connection reuse. A session object is different from Django's login session: the former is an HTTP-client convenience, while the latter preserves a web user's state between browser requests.

**Source consulted:** [Requests Quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) and [Requests developer interface](https://requests.readthedocs.io/en/latest/api/).

## 2. JSON and XML

### JSON

JavaScript Object Notation is a language-independent, text-based interchange format. Its values include objects, arrays, strings, numbers, booleans, and null. Although its syntax originated in JavaScript, Python and many other languages can produce and consume it. Web APIs commonly use JSON for request and response bodies, and applications also use it for configuration or structured files.

```json
{
  "product": "Sneakers",
  "price": 30.00,
  "inStock": true,
  "tags": ["footwear", "everyday"]
}
```

**Advantages**

1. The small grammar is easy for people to read and for software to parse.
2. Objects and arrays map naturally to dictionaries and lists in many languages.
3. It normally uses less markup than an equivalent element-heavy XML document.
4. Native JavaScript support makes it particularly convenient for browser applications.
5. Built-in strings, numbers, booleans, and null cover common API data without defining custom text types.

**Disadvantages**

1. Standard JSON has no comment syntax, which can make long configuration files harder to explain.
2. The core format has no date, binary-data, or decimal-money type; applications need conventions for these values.
3. It has no native namespace mechanism for mixing independently defined vocabularies.
4. Schema validation is not part of the base JSON specification and needs a separate convention such as JSON Schema.
5. Parsers can differ in numeric range or precision, so identifiers and monetary values need careful representation.

**Sources consulted:** [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259) and the [JSON Schema documentation](https://json-schema.org/).

### XML

Extensible Markup Language represents a tree of elements. Elements can contain text, attributes, other elements, or a mixture of text and child elements. XML is used for documents, data exchange, publishing, configuration, and established industry formats. Related specifications provide namespaces, schema validation, querying, and transformations.

```xml
<product inStock="true">
  <name>Sneakers</name>
  <price currency="USD">30.00</price>
  <tags><tag>footwear</tag><tag>everyday</tag></tags>
</product>
```

**Advantages**

1. Attributes and mixed content can represent documents as well as simple data structures.
2. Namespaces help combine vocabularies without giving every name a global prefix convention.
3. Mature schema tools can describe and validate structure and textual data types.
4. XPath, XSLT, and related tools support querying and transforming documents.
5. Comments and processing instructions can be included within the document itself.

**Disadvantages**

1. Repeated opening and closing tags make payloads more verbose.
2. Mapping elements, attributes, and mixed content into ordinary language objects is often less direct than JSON mapping.
3. The broad ecosystem adds complexity: namespaces, schemas, entities, and transformations all require understanding.
4. Poorly configured parsers can expose risks such as external-entity expansion, so secure parser settings are important.
5. XML values are fundamentally text unless a schema or application supplies more specific typing.

**Source consulted:** [W3C XML 1.0, Fifth Edition](https://www.w3.org/TR/xml/).

## 3. RESTful APIs

Representational State Transfer is an architectural style for distributed systems. A RESTful HTTP API exposes resources at stable URLs and exchanges representations of those resources. For example, `/products/3/` identifies a product; a JSON response is a representation, not the database row itself. Clients use consistent HTTP methods and status codes: GET to retrieve, POST to create, PUT or PATCH to update, and DELETE to remove.

A REST interaction keeps client and server concerns separate. Requests are stateless: each carries the information needed to understand it, including authentication where required. A uniform interface, cacheable responses where appropriate, and optional intermediary layers help the system scale and evolve. In practice, an application can use REST to provide product data to a web interface, mobile app, partner service, or internal microservice without sharing its database directly.

```text
GET /api/products?store=4
Accept: application/json
Authorization: Bearer <token>

200 OK
Content-Type: application/json
```

**Advantages**

1. Client and server implementations can change independently when the resource contract remains stable.
2. Standard URLs, methods, representations, and status codes make APIs easier to learn and test.
3. Stateless requests can be distributed across server instances without restoring a particular client's prior request state.
4. Explicit caching can reduce repeated work and improve response times.
5. JSON, XML, and other representations can share the same resource model and HTTP infrastructure.

**Disadvantages**

1. A client may need several requests to assemble related information, which can increase latency.
2. Fixed resource representations can return more or less data than a particular screen needs.
3. REST is an architectural style rather than one implementation standard, so teams can interpret its details inconsistently.
4. Authentication, authorization, rate limiting, validation, and safe error responses still require careful implementation.
5. Versioning and changing established resource contracts can be difficult when external clients depend on them.

**Sources consulted:** Roy Fielding's [REST dissertation chapter](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm) and [IBM's REST API overview](https://www.ibm.com/think/topics/rest-apis).
