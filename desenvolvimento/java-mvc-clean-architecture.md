---
name: java-mvc-clean-architecture
description: The user's standard for Java and Spring Boot backends. By default it builds in layered Spring MVC (config, controller, enums, exceptions, model, repository, service, util) following SOLID, with small methods and the narrowest visibility. Clean Architecture (core and infra) is a second mode, used only when the user explicitly asks for it. Also covers JPA mapping, transaction boundaries, Request/Response/DTO naming, field validation left to the frontend, REST semantics, logging (where, level and message) and Docker. Use for any Java or Kotlin backend task — starting a project; creating or changing controllers, services, entities, repositories, mappers, exception handlers, Spring configuration or tests (it defines the mandatory test model for Java projects); designing an endpoint; debugging N+1 queries or LazyInitializationException; or deciding where a business rule belongs. Trigger it even for small backend edits, since a single rule in the wrong layer is what erodes an architecture over time.
---

# Java MVC and Clean Architecture

## Responsibility

Keep Java backends organized the way the user organizes them: each class in the folder of its role, business rules in one place, small methods and nothing more visible than it needs to be.

The point is not purity. Code organized this way stays cheap to read, test and change for years; rules spread over controllers and entities, and methods that do five things, do not.

## Which architecture to use

| Situation | Architecture |
|---|---|
| New Spring Boot project, or any request that does not mention architecture | **Spring MVC**, described in this file |
| The user asks for Clean Architecture in the request ("usa Clean Arch", "no modelo CleanArch", "roda com essa skill usando o Clean Arch") | **Clean Architecture**: read `references/clean-architecture.md` before writing code and follow its folders exactly |
| The project already exists | The one it already has |

- **Spring MVC is the default, always.** Do not ask which one to use, and do not suggest Clean Architecture because the project is large or has many rules.
- **The name of this skill is not a request.** It names the two models it covers. Loading it, or the user saying "usa a skill java-mvc-clean-architecture", means Spring MVC. Clean Architecture needs the user to ask for the model itself. The skill was called `java-clean-architecture` before, and older documents may still use that name.
- The choice holds for the whole project. Never mix the two: no `usecase/` or `gateway/` in an MVC project, no `service/` or `util/` in a Clean Architecture one.
- Everything in this file about SOLID, naming, persistence, APIs, code style, logging and tests holds in both modes, except where the reference states otherwise.

## Respect what exists first

Read the existing code before restructuring anything. A project with an established structure, even an imperfect one, is better served by consistency than by another layout imposed halfway.

- If the project already has a convention, follow it and mention the divergence from these guidelines rather than silently correcting it.
- Never migrate package structure as a side effect of an unrelated task. Reorganizing a whole project is the job of `refactor-project`.

## The Spring MVC layout

```
<base package>/
  <Projeto>Application.java
  config/                   Spring configuration, security, filters and beans
  controller/<recurso>/     <Recurso>Controller + <Recurso>Docs
  enums/                    domain enums
  exceptions/               one exception per business failure
    dto/                    ErrorResponse
    handler/                GlobalExceptionHandler
  model/
    dto/<recurso>/          Request, Response and DTO records, and projections
    entity/<recurso>/       JPA entities
    mapper/<recurso>/       MapStruct mappers
  repository/<recurso>/     Spring Data repositories and Specifications
  service/<recurso>/        business rules, calculations and scheduled jobs
  util/                     pure functions used by more than one class
```

The resource package is singular, lowercase and without separators (`compraparcelada`), and every layer uses the same one. Create a folder when its first class appears: a project without shared functions has no `util/`.

| Folder | Holds | Does not hold |
|---|---|---|
| `controller` | The endpoints: receives the `Request`, calls the service, answers with the `Response` and the status | Business rules, repositories, calculations, `@Transactional` |
| `service` | Every business rule and the transaction boundary | HTTP (`ResponseEntity`, `HttpStatus`, cookies), records and DTOs declared inside it |
| `repository` | Queries | Rules, decisions |
| `model/entity` | The mapping of the table | Rules, JSON annotations |
| `model/dto` | Data that enters, leaves or passes between classes | Access to a repository or service |
| `model/mapper` | Conversion between entity and DTO | Calculations and decisions |
| `config` | Spring configuration | Hidden business behaviour |
| `util` | Stateless functions, such as `ValorUtil` and `TextoUtil` | Beans, repositories, rules that belong to one resource |

A practical check: if a rule could not be exercised without an HTTP request, it is in the wrong place. A controller with an `if` about business state is a rule that no test will find.

**`util/` in detail.** A `final class <Assunto>Util` with a private constructor and `public static` methods that depend only on their parameters. A function enters it when a second class needs it; while only one class uses it, it is a private method there. Name it after its subject, never `Utils`, `Helper` or `Funcoes`. If it needs a repository or another bean, it is a service.

## SOLID

Apply these while writing, not in a later cleanup.

**S, one responsibility.** A class has one reason to change, and a method does one thing.

- Split a service by what it takes care of, not by size alone. In a login, `LoginService` checks the password, `SessaoService` takes care of the session and `TentativaLoginService` counts the errors. The sign that it is time to split is a group of methods that uses dependencies the others do not touch.
- Past about 300 lines, look for a second responsibility before adding anything else to the class.

**O, open to extension.** A new case should arrive as new code, not as one more branch in an `if` that already exists in several places. When the same `switch` over a type shows up a second time, move the behaviour to the enum or to one class per type.

**L, substitution.** A subclass works wherever the parent does, without refusing or emptying an inherited method. Inherit only to share steps that the subclasses really have in common; otherwise inject the collaborator.

**I, small interfaces.** An interface has only what its caller uses, one `*Docs` per controller, one repository per entity. A method receives what it needs, not a whole object to read one field, unless the object is what the method is about.

**D, dependency inversion.** Dependencies come in through the constructor (`private final` + `@RequiredArgsConstructor`), never through `new`, a static call to a bean or, outside the tests, an `@Autowired` field. An external system, such as e-mail, storage or another API, gets its own class, so that the business rule does not know the technology.

**The limit.** The user agreed that a principle applied where it does not help makes the code worse. Do not create an interface with a single implementation (`ContaService` + `ContaServiceImpl`), a base class to share two lines, or a factory or strategy where an `if` is enough. The gateways of the Clean Architecture mode are the exception, because there the interface is what keeps the core free of frameworks.

### Small methods

A public service method reads like a summary of the operation; each step is a private method with a name that says what it does:

```java
    @Transactional
    public LancamentoResponse salvar(LancamentoRequest lancamentoRequest) {
        var conta = buscarConta(lancamentoRequest.idConta());
        validarSaldo(conta, lancamentoRequest);

        var lancamento = lancamentoRepository.save(montarLancamento(lancamentoRequest, conta));
        atualizarSaldo(conta, lancamento);

        return lancamentoMapper.toResponse(lancamento);
    }
```

- **Aim for up to 20 lines. Past 30, split**, unless the method only assembles one object in order, with no decision along the way.
- Split when a piece can be named: a validation, a search, a calculation, the assembly of an object. If the best name is `parte1`, or the piece would need six parameters, the cut is in the wrong place.
- At most two levels of nesting. Leave early with `return` or an exception instead of opening another `else`, and extract the body of a loop that does more than one thing.
- No boolean parameter that makes the method do two different things: write two methods.
- Order: the public methods first, then the private ones, in the order they are called.

### The narrowest visibility that works

Start at `private` and open only when a real caller requires it.

| Who uses it | Visibility |
|---|---|
| Only the class itself | `private` |
| The class and its subclasses | `protected` |
| Another class, or the framework (`@Bean`, `@ExceptionHandler`, `@Scheduled`, `@EventListener`, an override, an endpoint) | `public` |

- This covers methods, fields, constants, constructors and nested classes. A field is always `private`, except in an abstract class whose subclasses use it, where it is `protected`. A constant is `public` only when another class reads it.
- A class created for others to extend is `abstract`, and what it offers to them is `protected`, not `public`.
- **`static` only where there is no instance.** In a service, controller, exception handler, configuration class or enum, a helper method belongs to the instance, and a method reference to it is `this::metodo`, not `Classe::metodo`. The user rejected `private static` helpers in services explicitly. `static` stays in utility classes (`*Util`), Specification classes, a record's or domain object's factory (`VariacaoDTO.entre`) and the helpers that factory calls, the `@Named` methods a MapStruct `uses` class exposes, constants and `main`.
- Do not make something `public` for a test. Test it through the public method that uses it.
- **`@Transactional`, `@Cacheable` and `@Async` methods stay `public`** and are called from another class. Spring applies them through a proxy, so on a `private` method, or in a call from inside the same class, they silently do nothing. Check this whenever a method is extracted or a class is split.

## Where types live

Data-carrying types go in the model package, never in a service, controller, or repository package. That covers every record and class whose job is to hold a shape: requests, responses, query projections, and the small internal DTOs a service invents to pass a computed value around — a resolved date range, a reconstructed series, an intermediate total.

A `service` package holds services. A `controller` package holds controllers and their documentation interfaces. A `repository` package holds repositories. When a service needs a helper record, create it under the model/DTO tree beside the DTOs of the same domain and import it, rather than declaring it next to the service that happens to be the first caller — the second caller would otherwise have to reach into a service package for a type.

Mirror the DTO tree's own shape when placing it: a projection that feeds one endpoint's DTOs belongs in a subpackage of that endpoint's DTO package, not in a parallel top-level package of its own.

### Request, Response and DTO

The name says where the data is. The user defined three names, and each one has a single place:

| Name | What it is | Where it goes |
|---|---|---|
| `<Nome>Request` | What the API receives: the body of a `POST`, `PUT`, `PATCH` or `DELETE`, and the filters of a `GET` | From the controller to the service |
| `<Nome>DTO` | The data in transit inside the application, between classes | Never enters or leaves the API |
| `<Nome>Response` | What the API returns, its nested parts included | From the service to the controller and the frontend |

A controller never receives or returns a `DTO`, an entity or loose fields: `PorteiroRequest` comes in and `PorteiroResponse` goes out. The three live together in `model/dto/<recurso>/`, as records.

**The `DTO` in the middle exists only when it is needed.** When the service can work with the `Request` directly, it does. Create `PorteiroDTO` when the data gains something the request does not have (the logged user, a password hash, a calculated value), when the same operation is also called by something other than the controller, or when one service passes a set of values to another. The mapper converts, with one name per direction: `toDTO`, `toEntity`, `toResponse`.

```java
    @Transactional
    public PorteiroResponse salvar(PorteiroRequest porteiroRequest) {
        var porteiroDTO = porteiroMapper.toDTO(porteiroRequest, passwordEncoder.encode(porteiroRequest.senha()));
        validarUsuarioLivre(porteiroDTO);

        return porteiroMapper.toResponse(porteiroRepository.save(porteiroMapper.toEntity(porteiroDTO)));
    }
```

- The creation body takes the resource's name, without the verb: `ContaRequest`, not `SalvarContaRequest`. The same one serves `POST` and `PUT` when the fields are the same.
- An update or deletion body with its own fields takes the verb: `AtualizarMetaRequest`, `DeletarPorteiroRequest`.
- The filter of a listing takes `Filtro`: `FiltroLancamentoRequest`. The input of a computed query takes the resource's name: `SimulacaoRequest`, `DashboardRequest`.
- One record never serves two of the three roles. When the fields are the same, create one of each.
- Never combine the suffixes: `ContaRequestDTO` and `ContaResponseDTO` are the names this rule replaces.
- Query projections keep the name of what they bring, without a suffix.

A project that already uses `RequestDTO` and `ResponseDTO` keeps them until the user asks for the change; new files there follow the project. When a frontend of the same user mirrors these types, rename them there in the same piece of work.

### Three or more values become one object

A method does not receive a list of loose fields. The user rejected signatures such as `salvar(String nome, String telefone, String email)` explicitly.

| Loose values | Signature |
|---|---|
| One or two | They stay as parameters: `buscar(UUID id)`, `listar(LocalDate dataInicial, LocalDate dataFinal)` |
| Three or more | One object: `salvar(PorteiroRequest porteiroRequest)` |

- It holds in the controller, the service, the repository and in private methods.
- Count the loose values: text, number, date, enum, id. A `Request`, a `DTO`, an entity, the logged user or a `Pageable` is already an object, so `atualizar(UUID id, PorteiroRequest porteiroRequest, UsuarioDTO usuarioLogado)` is fine.
- A JSON body is always a `Request`, even with a single field.
- In the controller the object is a `Request`. Between services it is the `Request` that arrived or a `DTO`.
- Do not count constructors, a record's or domain object's factory, `@Bean` methods, or a signature the framework defines: building an object from its fields is their job.

In a repository, a derived query needs one parameter per criterion, so with three or more criteria write the `@Query` and read the object with SpEL, or use a Specification when the filters are optional:

```java
    @Query("""
            SELECT l FROM Lancamento l
            WHERE l.tipo = :#{#filtro.tipo}
              AND l.data BETWEEN :#{#filtro.dataInicial} AND :#{#filtro.dataFinal}
            """)
    Page<Lancamento> buscarPorFiltro(FiltroLancamentoRequest filtro, Pageable pageable);
```

## Transactions

Transaction boundaries belong at the service, not the controller and not the repository. That is the layer that knows what constitutes one complete unit of work.

- Keep transactions as short as the work allows. Never hold one open across an HTTP call to an external system.
- Use `@Transactional(readOnly = true)` for queries — it lets the persistence provider skip dirty checking.
- Remember Spring's proxy model: a `@Transactional` method called from inside the same class bypasses the proxy and runs without a transaction. This silently does nothing and is a common source of "the rollback didn't happen".

## Persistence

When using JPA:

- Map relationships to reflect the real model, and default `@ManyToOne` and `@OneToOne` to `FetchType.LAZY` — they are `EAGER` by default, which is where most accidental query storms begin.
- Solve N+1 explicitly with a fetch join, `@EntityGraph`, a projection, or a batch size — not by widening fetch types.
- Never switch `LAZY` to `EAGER` to make a `LazyInitializationException` disappear. That exception is telling you the data was accessed outside a valid persistence context; the fix is to fetch what you need inside the transaction, or to map to a DTO before leaving it.
- Paginate anything that can grow. A `findAll` on a table with real data is an outage waiting for the right Tuesday.
- Be deliberate about cascades, especially `REMOVE` and `orphanRemoval` — these delete data.

**N+1 in practice.** The problem — one query for the orders, then one per order for its items:

```java
List<Order> orders = repository.findAll();
orders.forEach(o -> o.getItems().size());
```

The fix — fetch what the operation needs, in one query:

```java
@Query("select distinct o from Order o join fetch o.items where o.status = :status")
List<Order> findByStatusWithItems(@Param("status") OrderStatus status);
```

## Mapping

Use the project's established mapping approach. If MapStruct is already in use, use MapStruct — introducing a second mapping strategy alongside it doubles the places a field can be forgotten.

Keep mapping mechanical. The moment a mapper starts computing a value or deciding something conditionally, that logic belongs in the service.

A service does not assemble an entity with a run of `objeto.setX(...)`: that is the mapper's `toEntity`, or an update method with `@MappingTarget`. The user rejected those runs explicitly. What stays in the service is a change of state of one or two fields, such as `setAtivo(false)` or `setFim(agora)`.

## APIs

- **The API does not validate fields or filters; the frontend does.** The user decided this explicitly. The frontend guarantees that what it sends is filled in and in the shape the API expects, and the API holds only business rules. See `Validation belongs to the frontend` below.
- **Never expose persistence entities directly** when the architecture expects DTOs. Doing so leaks the schema into the contract and makes every column rename a breaking change.
- **Use honest HTTP semantics:** 200 for a successful read, 201 with `Location` for a creation, 204 for a successful no-content operation, 400 for malformed input, 401 versus 403 correctly, 404 for a missing resource, 409 for a conflict, 422 for semantically invalid input, 500 only for genuine faults.
- **Keep error responses consistent.** One shape, produced by a `@RestControllerAdvice`, carrying enough for the caller to act — and never a stack trace.
- Do not leak SQL or internal identifiers in error text.

### Validation belongs to the frontend

Do not write Bean Validation (`@Valid`, `@NotNull`, `@NotBlank`, `@Size`, `@Positive`, `@Pattern`), do not add `spring-boot-starter-validation`, and do not check in a service whether a field came null, blank, too long, out of range, or whether a period is inverted. By the time a request reaches the service, the frontend has already guaranteed it.

What stays in the API is the rule that depends on what is stored or on how the data relate to each other: a withdrawal larger than the balance, a duplicated account, a category of the wrong type, a future entry marked as paid, a transfer to the account it came from, a record that does not exist. If the rule could be checked by looking at one field alone, it belongs to the frontend.

Three things make this safe, and they are not optional:

- **The database is the safety net.** Every column keeps its `NOT NULL`, `CHECK`, length and foreign key, and `DataIntegrityViolationException` answers 409 without leaking SQL. A new column arrives with its constraint.
- **The rule moves, it does not disappear.** Before removing a validation from the API, or when adding a field, confirm that the frontend enforces it, and write it there in the same piece of work when it does not. List what neither the frontend nor the database covers and tell the user.
- **Security is not field validation.** Authentication, authorization, ownership of the record and any check that protects one user from another stay in the API, because a request can be made without the frontend.

Parsing is not validation either: a malformed JSON body, an invalid date or an unknown enum value keeps answering 400 through the exception handler.

In a project that already validates with Bean Validation, do not strip it as a side effect of an unrelated task; mention the divergence and offer the change. An API consumed by third parties is the exception to the whole section: there the client is not under the user's control, so ask before leaving the validation out.

### Controllers and routes

A controller method never receives a list of loose fields. Three or more query parameters become one `Request`, and the service receives that same object:

```java
    @Override
    public ResponseEntity<SimulacaoResponse> buscarSimulacaoCompra(SimulacaoRequest simulacaoRequest) {
        return ResponseEntity.ok(simulacaoCompraService.simular(simulacaoRequest));
    }
```

Path variables and one or two query parameters (`mes`, `tipo`) stay loose. In the `*Docs` interface the `Request` of a `GET` is annotated with springdoc's `@ParameterObject`, so Swagger keeps showing one field per parameter; `@Parameter` and `@DateTimeFormat` go on the record components, and a default value goes in the record's compact constructor. A default in an enum or number needs `@Parameter(schema = @Schema(implementation = Integer.class, defaultValue = "0"))`, or Swagger shows the field as a string. A value in the wrong format arrives as `MethodArgumentNotValidException` with `FieldError.isBindingFailure()`, even without Bean Validation, and the handler answers it exactly like `MethodArgumentTypeMismatchException`.

Name controller methods — and the methods of the `*Docs` interface they implement — after what they do in the domain, in the project's language, never after the HTTP verb. `getCartoes`, `postCartao`, `putCartao` and `deleteCartao` are exactly the names this rule replaces:

- `POST` → `salvar<Recurso>` (`salvarCartao`), also when it appends to an existing resource (`salvarPreco`, `salvarAporte`, `salvarPagamentoFatura`). Never `registrar`, `criar` or `cadastrar`: the user rejected `registrar` explicitly.
- `PUT` → `atualizar<Recurso>` (`atualizarCartao`).
- `DELETE` → `deletar<Recurso>` (`deletarCartao`), the same verb as the service's `deletar`.
- `GET` of a collection → `listar<Recursos>` (`listarCartoes`, `listarDespesasRecorrentes`). `GET` of one item or of a computed summary → `buscar<Recurso>` (`buscarFatura`, `buscarCarteira`, `buscarVisaoGeral`, `buscarResumo`).

Order the methods by HTTP verb, in the controller and in its `*Docs` alike: every `GET` first, then every `POST`, then every `PUT`/`PATCH`, and every `DELETE` last. Within a group, keep the resource's main operation before the ones on sub-resources (`salvarMeta` before `salvarPreco`).

Routes are written in the project's language too: nouns, plural for collections, kebab-case, no accents — `/v1/contas`, `/v1/contas/origens`, `/v1/despesas-recorrentes`, `/v1/metas/{id}/precos`, `/v1/orcamentos/visao-geral`. When a frontend consumes the API, a route is contract: change it in the `*Docs` mapping, in the frontend's route file and in the API contract document in the same piece of work.

### The exception package

Errors are handled with one package, laid out the same way in every project:

```
exceptions/
    <Regra>Exception.java          one plain RuntimeException per business failure
    dto/
        ErrorResponse.java
    handler/
        GlobalExceptionHandler.java
```

Each exception is a bare `RuntimeException` subclass named after the business failure in the project's own language (`ConsultaNaoEncontradaException`, `HorarioConsultaIndisponivelException`), carrying only a message constructor. No status codes, no error codes, no fields — the handler decides the HTTP mapping, and one exception type per failure is what lets it.

`ErrorResponse` is the single response shape, close to RFC 7807: `status`, `title`, `instance`, `type` (a `URI`), `detail`, `timestamp`. It carries a convenience constructor that takes `type` as a `String`, calls `URI.create` and stamps `LocalDateTime.now()`, so no handler builds a URI or a timestamp by hand. Annotate every component with `@Schema`.

`GlobalExceptionHandler` is a `@RestControllerAdvice` with one `@ExceptionHandler` method per exception type, each following the same shape:

```java
    @ExceptionHandler(HorarioConsultaIndisponivelException.class)
    public ResponseEntity<ErrorResponse> handleHorarioConsultaIndisponivelException(HorarioConsultaIndisponivelException ex, HttpServletRequest pHttpServletRequest) {

        var response = new ErrorResponse(
                HttpStatus.CONFLICT.value(),
                "Horário de Consulta Indisponível!",
                pHttpServletRequest.getRequestURI(),
                "/<AppName>/problems/horario-consulta-indisponivel",
                ex.getMessage());

        return ResponseEntity.status(HttpStatus.CONFLICT).body(response);
    }
```

The details that make it that shape: the method is named `handle<ExceptionName>`; the second parameter is always `HttpServletRequest pHttpServletRequest`; a blank line follows the signature; the result is built into a local `var response`; `instance` is always `pHttpServletRequest.getRequestURI()`; `type` is always `/<AppName>/problems/<kebab-slug>`; `title` is a short phrase in the project's language ending in `!`; `detail` is `ex.getMessage()`, or a fixed sentence when the exception's own message is too technical to show, with the exception going only to the log. A 400 returns `ResponseEntity.badRequest()`, everything else `ResponseEntity.status(HttpStatus.X)`.

Always cover, beyond the project's own exceptions: `MethodArgumentNotValidException` (a query parameter in the wrong format, answered like the type mismatch), `HttpMessageNotReadableException`, `MethodArgumentTypeMismatchException`, `IllegalArgumentException`, `EntityNotFoundException`, `NoResourceFoundException`, `DataIntegrityViolationException`, and a final `Exception` fallback returning 500. Order the methods by status: the 400s, then the 404s, then the 409s, then the 500.

When the project has Spring Security, the same class also implements `AuthenticationEntryPoint` and `AccessDeniedHandler`, writing the identical `ErrorResponse` to the response with an `ObjectMapper` for 401 and 403 — so an unauthenticated call and a failed business rule look the same to the caller.

## Code style

These are not suggestions to weigh against readability arguments. Write the code this way from the start; do not produce a commented draft and clean it up afterwards.

**Write no comments and no Javadoc.** Not on classes, not on methods, not on fields, not on constants, not above a query, and no `/* ---- */` banners separating sections of a class. The code carries its meaning in the names of classes, methods, and variables — if a line seems to need a comment to be understood, rename things or extract a method until it does not. Explanations of *why* a rule exists belong in the answer to the user, in the commit message, or in the project's documentation, never in the source file.

The rule covers every file in the project, not only `.java`, and every comment syntax: `//`, `/* */` and `/** */` in Java, `build.gradle.kts` and `settings.gradle.kts`; `--` and `/* */` in Flyway migrations; `#` in `application.yml`, `.properties`, `Dockerfile`, `docker-compose.yml`, `.gitignore` and `.gitattributes`; `<!-- -->` in `pom.xml`, `log4j2.xml` and any other XML.

The `dependencies` block of `build.gradle.kts` is the one place that **must** carry comments: every group of dependencies has a `// Nome` label on the line above it. The groups and their order are fixed — `// Spring Boot` (devtools and the `spring-boot-starter-*` that have no group of their own, `starter-flyway` included), then the integration groups the project has (`// Redis` for cache and data-redis, `// RabbitMQ` for amqp, `// gRPC - Protobuf` for `io.grpc` and protobuf), `// MapStruct` (with `lombok-mapstruct-binding`), `// Banco de dados` (the JDBC driver and `flyway-database-*`), `// Lombok`, `// Logging` (log4j2 starter, slf4j and the log4j bridges), `// Swagger` (springdoc) and `// Testes` (every `test*` configuration). Groups are separated by one blank line, the block opens with a blank line after `dependencies {` and closes with a blank line before its `}` — the one place where a blank line precedes a closing brace — and inside each group the lines run from the shortest to the longest. When a dependency is added, put it in its group at the position its length dictates; when a project has an unlabeled or differently named block (`// Tests`, `// PostgreSQL`), bring it to this shape. Only add or remove dependencies when the task asks for it.

```kotlin
dependencies {

    // Spring Boot
    developmentOnly("org.springframework.boot:spring-boot-devtools")
    implementation("org.springframework.boot:spring-boot-starter-webmvc")
    implementation("org.springframework.boot:spring-boot-starter-flyway")
    implementation("org.springframework.boot:spring-boot-starter-data-jpa")

    // MapStruct
    implementation("org.mapstruct:mapstruct:1.6.3")
    annotationProcessor("org.mapstruct:mapstruct-processor:1.6.3")
    annotationProcessor("org.projectlombok:lombok-mapstruct-binding:0.2.0")

    // Banco de dados
    runtimeOnly("org.postgresql:postgresql")
    implementation("org.flywaydb:flyway-database-postgresql")

    // Lombok
    compileOnly("org.projectlombok:lombok")
    annotationProcessor("org.projectlombok:lombok")

    // Logging
    implementation("org.springframework.boot:spring-boot-starter-log4j2")

    // Testes
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
    testImplementation("org.springframework.boot:spring-boot-starter-test")
    testImplementation("org.springframework.boot:spring-boot-starter-webmvc-test")

}
```

Any other label that only names a group is a comment and goes, such as `### IntelliJ IDEA ###` above a block of `.gitignore` entries; the blank line between groups is what separates them. Templates such as Spring Initializr ship these labels, so delete them as soon as the file enters the project instead of carrying them forward. When touching a file that still has comments, remove them all and add none — apart from the dependency labels above, the projects carry no comments at all.

There are four exceptions. The dependency labels of `build.gradle.kts`, described above. `.env` and `.env.example` keep their comments, because there they explain each variable to whoever sets up the environment. An annotation or directive the compiler or a tool reads, such as `@SuppressWarnings` or a `// NOSONAR` pragma the project already uses, is not a comment. And files a tool generates and overwrites — the Gradle wrapper scripts `gradlew` and `gradlew.bat`, or `mvnw` — are left as generated, license header included, since the next `gradle wrapper` rewrites them anyway. Add a real comment only when the user explicitly asks for one, and then only where they asked.

**Order every field list from the shortest line to the longest.** This applies to injected dependencies (`private final`) and to constant blocks (`private static final`) alike — the measure is the visual length of the whole line, not the type name and not alphabetical order:

```java
    private final FaturaService faturaService;
    private final ContaRepository contaRepository;
    private final CategoriaMapper categoriaMapper;
    private final LancamentoMapper lancamentoMapper;
    private final CategoriaRepository categoriaRepository;
    private final LancamentoRepository lancamentoRepository;
    private final InvestimentoRepository investimentoRepository;
```

Any class that injects another follows this. When you add a dependency to an existing class, reorder the whole block rather than appending to the end. The same shortest-to-longest rule governs the other lists these projects keep by hand, such as the dependency lines in `build.gradle.kts` and the tool list in the README.

**Leave no blank line before a closing brace, and no blank line at the end of a file.** A `}` sits on the line immediately after the last statement, field, or method it closes, and the file's final `}` is the last character in the file — no trailing newline after it.

```java
public class RequisicaoInvalidaException extends RuntimeException {

    public RequisicaoInvalidaException(String mensagem) {
        super(mensagem);
    }
}
```

The blank line after the class declaration stays; the one before the closing brace does not. The same rule applies to methods, enums, interfaces, and records. In a record whose components are spread over several lines, the blank line before `) {}` is part of the component list and is kept — the rule is about `}` closing a body, not about a record header.

**Write a literal used in one place directly where it is used.** A `private static final` constant holding a literal exists only when the same value is referenced in two or more places in the class. A message thrown once, a label string, a page size, a scale used by a single `setScale` — each goes literal at its point of use:

```java
    private Conta buscar(UUID id) {
        return contaRepository.findById(id)
                .orElseThrow(() -> {
                    log.error("Conta não encontrada! - ID: [{}]", id);
                    return new ContaNaoEncontradaException("Conta não encontrada!");
                });
    }
```

Count references in the code, not the flows that reach them: a constant read only inside a `buscar(id)` helper that both `atualizar` and `deletar` call is still used in one place, and belongs inline in `buscar`. Extracting every message to the top of the class for organisation is exactly the habit this rule removes. When you touch a class that already has a single-use literal constant, inline it.

The rule is about literals — messages, other strings, numbers, characters. A value that is an object built by a call may stay a `private static final` even when it is used once, because naming it keeps the call site readable: `Sort.by(Sort.Order.desc("data"), Sort.Order.desc("dataCriacao"))`, a `List.of(...)` fixing the order of enum values, `Collator.getInstance(...)`, `new BigDecimal("0.05")`, an array of month labels.

```java
    private static final Sort MAIS_RECENTES_PRIMEIRO = Sort.by(Sort.Order.desc("data"), Sort.Order.desc("dataCriacao"));
```

**End every error message with `!`.** That covers the text passed to business exceptions, and the fixed `title` and `detail` strings of the exception handler. When an external contract writes a message ending in a period (`Conta não encontrada.`), keep its wording and swap only the final period for `!`; periods between sentences stay as they are.

## Logging

Every API logs what it does. The user asked for this explicitly: a service without logs is unfinished work.

**The line.** Log4j2 with the class name in parentheses, supplied by the pattern (`%c{1}`) and never typed in the message:

```
%d{HH:mm:ss.SSS} [%t] %-5level (%c{1}) - %msg%n
21:07:54.216 [http-nio-9029-exec-6] INFO  (UnidadeService) - Salvando a unidade... - Usuário: [76efb360-...]
```

The same pattern goes in the console and in the file. The console wraps it in `%highlight{...}{ERROR=red, WARN=yellow, INFO=green, DEBUG=white, TRACE=cyan}`. The file exists only in `prod`: a `RollingFile` in `/app/logs`, one per day, kept for 30 days.

**The three profiles.**

| Profile | Shows |
|---|---|
| `dev` and `test` | Everything: `<base package>: DEBUG`, `org.hibernate.SQL: DEBUG`, `org.hibernate.orm.jdbc.bind: TRACE` and `format_sql: true` |
| `prod` | `root: INFO`, so INFO, WARN and ERROR. Never SQL, and `org.hibernate.orm.jdbc.error: "OFF"`, because that logger writes the values the database refused |

### Where to log, and at which level

Logs are written together with the code, in every project, without waiting for the user to ask. Reading only the log, someone must be able to tell who did what, and why something was refused.

| Level | When | Example |
|---|---|---|
| `log.info` | Something normal that matters is happening or has happened: a login, a logout, a record being saved, changed or deleted, a query the user asked for, a job that started or finished | `Usuário entrou no sistema! - ID: [{}]` |
| `log.warn` | Something unusual, but the code **goes on without throwing**: a fallback was used, an external call will be tried again, an item in a batch was skipped, a blocked address was turned away by a filter | `Falha ao ler o cache! Buscando no banco... - Cache: {}` |
| `log.error` | The operation **failed or was refused**. It always comes on the line right before the `throw` | `Conta não encontrada! - ID: [{}]` |
| `log.debug` | Detail that only helps while developing, and what the screen repeats by itself, such as a refresh every 30 seconds | `Buscando o resumo... - Usuário: [{}]` |

**No `throw new` without a `log.error` right before it.** The user set this rule, and it has no exception by type: record not found, business rule, permission and technical failure all follow it. Older code that uses `log.warn` before a "not found" predates the rule: do not copy it. The same goes for an exception returned inside `orElseThrow`, which therefore needs a block lambda, never `() -> new X(...)` nor `X::new`:

```java
    private Conta buscar(UUID id) {
        return contaRepository.findById(id)
                .orElseThrow(() -> {
                    log.error("Conta não encontrada! - ID: [{}]", id);
                    return new ContaNaoEncontradaException("Conta não encontrada!");
                });
    }

    private void validarSaldo(Conta conta, SaqueRequest saqueRequest) {
        if (conta.getSaldo().compareTo(saqueRequest.valor()) < 0) {
            log.error("Saldo insuficiente para o saque! - ID da Conta: [{}]", conta.getId());
            throw new SaldoInsuficienteException("Saldo insuficiente!");
        }
    }
```

When wrapping a caught exception, pass it as the last argument, without a placeholder, so the stack trace is kept: `log.error("Falha ao enviar o e-mail! - ID do Usuário: [{}]", id, ex)`. Do not log and throw the same failure again in each layer it crosses: the class that creates the exception logs it.

**The points that always get a log:**

- **The start of each public service method** called by a controller, a job or a listener: `info`, on the first line.
- **The end of what creates something or changes the state of the system**: `info` with the new id, because the first line did not have it yet.
- **Access**: login, logout, expired session and change of permission are `info`. A refused login is `error`, before its `throw`, and never says what was typed.
- **Each `throw`**: `error`.
- **Each `catch` that does not throw again**: `warn` if the operation goes on, `error` if it was lost. An empty `catch` is never acceptable.
- **External systems** (another API, e-mail, storage, queue): `info` before the call, and `warn` or `error` when it fails.
- **Scheduled jobs**: `info` at the start and at the end, with how many records were handled.

```java
    @Transactional
    public UsuarioResponse salvar(UsuarioRequest usuarioRequest) {
        log.info("Salvando o usuário... - Perfil: {}", usuarioRequest.perfil());
        validarNomeLivre(usuarioRequest.nome());

        var usuario = usuarioRepository.save(usuarioMapper.toEntity(usuarioRequest));
        log.info("Usuário salvo! - ID: [{}] - Perfil: {}", usuario.getId(), usuario.getPerfil());

        return usuarioMapper.toResponse(usuario);
    }
```

These are models, not a list to copy. In each project, adapt the verb, the noun and the values to its domain.

### How to write the message

`<what is happening> - <Name>: <value> - <Name>: <value>`, in the project's language.

- **In progress:** gerund and ellipsis, `Salvando o usuário...`. **Done:** participle and `!`, `Usuário salvo!`. **Refused or failed:** what went wrong and `!`, `Já existe uma conta com esse nome!`.
- **Parameters:** say which record and, when the operation has a logged user, who asked, as in `- ID: [{}] - Usuário: [{}]`. Ids go in brackets, other values do not. Add what explains the refusal, such as the status, the type, the quantity or the period.
- The text of the `error` may be the same as the exception's. The parameters go only in the log.
- Use `{}` placeholders, never concatenation or `String.format`.
- **The class name comes from the logger.** Annotate the class with `@Slf4j`, above `@Service`, and the pattern prints it in parentheses. Never type the class or method name in the message.

### Where not to log

- Controllers, repositories, mappers, entities and `*Util` do not log: the service already told the story.
- A private step or an internal read that adds nothing to the first line of the operation.
- Inside a loop over records: log the total once.
- `GlobalExceptionHandler` logs only what no service logged: an unexpected error with the stack trace, denied access, and a data conflict with the constraint name instead of the exception, whose text carries the SQL.

**What never goes in a log:** a password, token, cookie or session code, and personal data such as a person's name, document, phone, e-mail, plate or the text searched. "Which user" is answered by the id. The name of something that is not a person, such as an account or a category, may appear.

## Docker

Follow PrismaAPI: `Dockerfile` in two stages (`gradle:jdk25` builds, `eclipse-temurin:25-jre` runs), `docker-compose-postgres.yml` for the development database and `docker-compose-<projeto>.yml` for production, with `SPRING_PROFILES_ACTIVE=prod`, `DATABASE_*` read from `.env`, `./logs:/app/logs` and `restart: always`. Keep `.env` in `.dockerignore` and `.gitignore`, and describe it in `.env.example`.

An API that filters by the caller's address sees Docker's gateway, not the real computer. Publish the port only on `127.0.0.1`, fix the subnet of the network and allow only its gateway.

## Testing

Every Java project is tested with one model, taken from the PrismaAPI suite. Write new tests this way from the start, and where this section differs from the generic `testing` skill (Testcontainers, `@DataJpaTest`, mocks, behaviour-style test names), this section wins. In a project whose existing suite follows a different shape, do not rewrite that suite as a side effect of an unrelated task; mention the divergence and offer the migration.

The model in one sentence: every test is an integration test that boots the full Spring context with `@SpringBootTest`, runs against a real PostgreSQL seeded by a test-only Flyway migration, rolls back at the end through `@Transactional`, and covers every endpoint, every public service method and every custom repository method with one test each.

### Layout

```
src/test/java/<base-package>/
    config/
        AbstractTest.java
        AbstractControllerTest.java
        TestDataBaseConfig.java
    controller/<recurso>/<Recurso>ControllerTest.java
    service/<recurso>/<Nome>ServiceTest.java
    repository/<recurso>/<Recurso>RepositoryTest.java
src/test/resources/
    db/test/V<next>__PopularBanco.sql
    requests/<recurso>/<acao><Recurso>Request.json
```

The test packages mirror the main packages exactly. There is one test class per controller, one per service class (a `service/conta` package with `ContaService` and `EvolucaoContaService` gets `ContaServiceTest` and `EvolucaoContaServiceTest`) and one per repository that declares its own query methods. There is no `src/test/resources/application*.yml`; the `test` profile lives in the main `application.yaml`:

```yaml
spring:
  config:
    activate:
      on-profile: test

  cache:
    type: none

  flyway:
    locations: classpath:db/migration,classpath:db/test
```

The seed file under `db/test` takes the next version after the last production migration, so it runs only in the `test` profile, after the schema exists. It fills the database with realistic, named records (an account called `Carteira`, an investment called `Bitcoin`) that the tests look up by name. When a new feature needs data to exercise, extend this seed file rather than inserting rows inside the test.

### Base classes

Create these three once per project, in `config/`, and never duplicate their annotations in the test classes.

```java
@Transactional
@ActiveProfiles("test")
@Import(value = TestDataBaseConfig.class)
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
public abstract class AbstractTest {

    protected <T> T buscar(JpaRepository<T, UUID> repository, Predicate<T> filtro) {
        return repository.findAll()
                .stream()
                .filter(filtro)
                .findFirst()
                .orElseThrow();
    }
}
```

```java
@Transactional
@AutoConfigureMockMvc
@ActiveProfiles("test")
@Import(value = TestDataBaseConfig.class)
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
public abstract class AbstractControllerTest extends AbstractTest {

    @Autowired
    protected MockMvc mockMvc;

    protected void testGet(String url) throws Exception {
        mockMvc.perform(get(url))
                .andExpect(status().isOk());
    }

    protected void testPost(String url, String requestBody) throws Exception {
        mockMvc.perform(post(url)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(requestBody))
                .andExpect(status().isCreated());
    }

    protected void testPut(String url, String requestBody) throws Exception {
        mockMvc.perform(put(url)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(requestBody))
                .andExpect(status().isOk());
    }

    protected void testDelete(String url) throws Exception {
        mockMvc.perform(delete(url))
                .andExpect(status().isNoContent());
    }
}
```

`TestDataBaseConfig` is a `@TestConfiguration` exposing a `DataSource` bean built with `DataSourceBuilder` for `org.postgresql.Driver`. It reads `DATABASE_IP`, `DATABASE_PORT`, `DATABASE_NAME`, `DATABASE_USER` and `DATABASE_PASSWORD` through `@Value("${VAR:default}")` fields, with defaults pointing at the local database of the project's `docker-compose`, and assembles the URL as `jdbc:postgresql://%s:%s/%s`.

On Spring Boot 4 the test dependencies are `spring-boot-starter-test` plus the per-module test starters the project uses (`spring-boot-starter-webmvc-test`, `spring-boot-starter-data-jpa-test`, `spring-boot-starter-flyway-test`) and `junit-platform-launcher` as `testRuntimeOnly`. `@AutoConfigureMockMvc` comes from `org.springframework.boot.webmvc.test.autoconfigure`.

### What the model does not use

No mocks: no Mockito, no `@MockitoBean`. No H2, no Testcontainers and no `@DataJpaTest` or `@WebMvcTest` slices: the context is always the full one, against the real PostgreSQL. No `@DisplayName`, `@Nested`, `@ParameterizedTest` or `@Sql`. No hardcoded UUIDs of seeded records. No static imports of assertions: write `Assertions.assertDoesNotThrow`, qualified.

### Test class shape

Every test class is package-private, annotated with `@SpringBootTest` only, and extends `AbstractTest` (service and repository tests) or `AbstractControllerTest` (controller tests). Dependencies come in through `@Autowired` fields, each field separated from the next by a blank line. Test methods are package-private `void` methods annotated with `@Test`; the controller ones declare `throws Exception`.

Name each test after the method it exercises, followed by `Test`:

- Controller: the controller method name — `listarContasTest`, `salvarContaTest`, `buscarEvolucaoTest`, `deletarContaTest`.
- Service: the service method name — `listarTest`, `salvarTest`, `atualizarTest`, `resumirCarteiraTest`.
- Repository: the repository method name, derived queries included — `findBySituacaoTest`, `existsByNomeIgnoreCaseAndInstituicaoIgnoreCaseTest`, `somarSaldoDoTotalTest`.

Every field list in a test class, `@Autowired` repositories and request `String` fields together, follows the shortest-line-to-longest rule from the code style section. The other style rules apply as well: no comments, no blank line before a closing brace, and the file ends at its final `}`.

### Getting IDs

Never hardcode an ID. Look up a seeded record by a readable attribute with the inherited `buscar`:

```java
        var idConta = buscar(contaRepository, conta -> conta.getNome().equals("Carteira")).getId();
```

When a test needs several IDs, declare one `var` per line before the call, then a blank line, then the call. A repository test that only needs some ID to exercise a query passes `UUID.randomUUID()`.

For a delete, use a seeded record that nothing else references. When every seeded record has dependents that would block the deletion, build a fresh entity with setters in the test and save it through the repository first:

```java
    @Test
    void deletarTest() {
        var conta = new Conta();

        conta.setNome("Conta sem histórico");
        conta.setInstituicao("Banco Aurora");
        conta.setTipo(TipoConta.CORRENTE);
        conta.setSaldo(BigDecimal.ZERO);
        conta.setSituacao(Situacao.ATIVO);
        conta.setIncluirNoTotal(true);

        var idConta = contaRepository.save(conta).getId();

        Assertions.assertDoesNotThrow(() -> contaService.deletar(idConta));
    }
```

Dates that feed a query or a request are relative to today (`LocalDate.now().minusMonths(1)`, `YearMonth.now()`), so the tests keep working as the calendar moves. A fixed date is fine only where the value is part of a request payload that does not depend on the current period.

### Controller tests

One test per endpoint, calling the helper that matches the verb: `testGet`, `testPost`, `testPut`, `testDelete`. The helpers already assert the success status (200, 201, 200, 204), so the test body is only the ID lookup and the call.

Request bodies live as JSON files in `src/test/resources/requests/<recurso>/`, named after the controller action: `salvarContaRequest.json`, `atualizarContaRequest.json`, `salvarAporteRequest.json`. A value that only exists at runtime (an ID of a seeded record, today's date) is written in the JSON as the string `"%s"` and filled in with `.formatted(...)` in the order it appears in the file:

```json
{
  "valor": 500.00,
  "data": "%s",
  "descricao": "Aporte mensal"
}
```

The JSON is loaded once per field in a `@BeforeEach setUp()`, with this exact shape:

```java
@SpringBootTest
class ContaControllerTest extends AbstractControllerTest {

    private String salvarContaRequest;
    private String atualizarContaRequest;

    @Autowired
    private ContaRepository contaRepository;

    @BeforeEach
    void setUp() throws IOException {
        if (salvarContaRequest == null) {
            salvarContaRequest = new String(Files.readAllBytes(Paths.get("src/test/resources/requests/conta/salvarContaRequest.json")));
        }

        if (atualizarContaRequest == null) {
            atualizarContaRequest = new String(Files.readAllBytes(Paths.get("src/test/resources/requests/conta/atualizarContaRequest.json")));
        }
    }

    @Test
    void listarContasTest() throws Exception {
        testGet("/v1/contas");
    }

    @Test
    void salvarContaTest() throws Exception {
        testPost("/v1/contas", salvarContaRequest);
    }

    @Test
    void atualizarContaTest() throws Exception {
        var idConta = buscar(contaRepository, conta -> conta.getNome().equals("Carteira")).getId();

        testPut("/v1/contas/" + idConta, atualizarContaRequest);
    }
}
```

A controller whose endpoints take no body has no request fields and no `setUp`.

### Service tests

One test per public service method. The test builds the input inline, one constructor argument per line, calls the method inside `Assertions.assertDoesNotThrow` and, when the method returns something, asserts it is not null:

```java
    @Test
    void salvarTest() {
        var contaRequest = new ContaRequest(
                "Conta investimento",
                "Banco Horizonte",
                TipoConta.CORRENTE,
                new BigDecimal("1500.00"),
                Situacao.ATIVO,
                true);

        var conta = Assertions.assertDoesNotThrow(() -> contaService.salvar(contaRequest));
        Assertions.assertNotNull(conta);
    }
```

The result variable is named after what it holds (`conta`, `contas`, `carteira`, `extrato`), and the `assertNotNull` sits on the line right after the call, with no blank line between them. A `void` method gets only `Assertions.assertDoesNotThrow(() -> ...)`.

### Repository tests

One test per method the repository declares itself, derived queries, `@Query` methods and `Specification`-based calls alike. Each test is a single `Assertions.assertDoesNotThrow` around the call, with plausible arguments inline, which proves the query parses, maps and runs against the real schema:

```java
    @Test
    void somarPorTipoTest() {
        Assertions.assertDoesNotThrow(() -> lancamentoRepository.somarPorTipo(TipoLancamento.RECEITA, LocalDate.now().minusMonths(1), LocalDate.now()));
    }
```

### Keeping the suite complete

Tests are part of the change, not a follow-up. In the same piece of work:

- A new endpoint gets its controller test, and its request JSON when it takes a body.
- A new public service method gets its service test.
- A new repository method gets its repository test; a new repository with custom methods gets its test class.
- A new resource gets all three test classes, its request JSON files, and the seed rows its tests look up.
- A renamed or removed method renames or removes its test.

Run `./gradlew test` with the project's PostgreSQL running (usually its `docker-compose-postgres.yml`). If the database cannot be brought up, say the tests were not run instead of reporting them as passing.

## Review checklist

- [ ] The architecture is Spring MVC, unless the user asked for Clean Architecture or the project already uses it
- [ ] Each class is in the folder of its role, and business rules are in the service, not in the controller, repository, entity or mapper
- [ ] No method does more than one thing or passes 30 lines without being a plain assembly, and no class has two responsibilities
- [ ] Everything is as private as its callers allow: `private` for the class itself, `protected` for subclasses, `public` only for another class or the framework
- [ ] No `static` helper outside `*Util`, Specifications, factories and `@Named` methods, and no function in `util/` used by a single class
- [ ] No interface with a single implementation and no abstraction without a second case
- [ ] Transaction boundary is at the service, and no external call happens inside it
- [ ] Relationships have deliberate fetch strategies; no accidental N+1
- [ ] Collection endpoints are paginated
- [ ] No entity is exposed directly in an API response
- [ ] No Bean Validation and no null, format, length or range check in the API; each of those rules exists in the frontend, and the database constraint backs it
- [ ] What enters the API is `<Nome>Request`, what leaves is `<Nome>Response`, and `<Nome>DTO` only travels inside; no record serves two of these roles
- [ ] No method in a controller, service or repository receives three or more loose values
- [ ] Status codes and error shape match the project's convention
- [ ] Controller and `*Docs` methods are named after the action (`salvarX`, `atualizarX`, `deletarX`, `listarX`, `buscarX`), not the HTTP verb, and routes are in the project's language
- [ ] The existing mapping approach was used
- [ ] Package structure was not restructured as a side effect
- [ ] Errors go through the `exceptions` package: one `RuntimeException` per failure, one `ErrorResponse` shape, one `GlobalExceptionHandler` method per type
- [ ] No record or DTO was declared in a service, controller, or repository package
- [ ] Field lists are ordered from the shortest line to the longest
- [ ] No comments and no Javadoc in any file touched — Java, Gradle, SQL, YAML, XML, `.gitignore` — except the `// Nome` label over each dependency group of `build.gradle.kts`, which is required
- [ ] The `dependencies` block follows the fixed groups and order (Spring Boot, integrations, MapStruct, Banco de dados, Lombok, Logging, Swagger, Testes), each group shortest line first, with a blank line after `{` and before `}`
- [ ] No blank line before any closing brace, and the file ends at its final `}`
- [ ] No `private static final` literal (message, string, number) is referenced in only one place; built objects such as `Sort.by(...)` may stay constants
- [ ] Every error message ends with `!`
- [ ] Every `throw new`, and every exception returned in `orElseThrow`, has a `log.error` on the line right before it
- [ ] Public service methods, logins, creations, external calls and jobs have their `log.info`; what is unusual but goes on has `log.warn`
- [ ] Messages carry the ids needed to find the record, with no personal data, and the class name comes from the `(%c{1})` of the pattern
- [ ] `dev` and `test` show the SQL; `prod` shows only INFO and above, and no SQL
- [ ] Every new or changed endpoint, public service method and repository method has its `<metodo>Test`, following the test model: `@SpringBootTest`, extends `AbstractTest` or `AbstractControllerTest`, real PostgreSQL with the test seed, IDs through `buscar`, no mocks
- [ ] `./gradlew test` was run against the database, or the answer says plainly that it was not
