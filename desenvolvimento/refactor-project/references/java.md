# Java / Spring Boot

`java-mvc-clean-architecture` defines how the code should look: layers, DTO names, controller method names, exceptions, comments, field order, tests. This file covers only what a cleanup needs on top of it. Where that skill says never to migrate the package structure as a side effect, note that here the migration is the task.

## Target structure

```
<base package>/
  <Projeto>Application.java
  config/                       Spring configuration and beans
  controller/<recurso>/         <Recurso>Controller + <Recurso>Docs
  enums/
  exceptions/                   one exception per business failure
    dto/  handler/
  model/
    dto/<recurso>/              RequestDTO, ResponseDTO, projections and internal records
    entity/<recurso>/
    mapper/<recurso>/
  repository/<recurso>/
  service/<recurso>/            services and scheduled jobs of the resource
  util/                         static helpers used by more than one class
```

`src/test/java` mirrors it. The resource package is singular, lowercase, no separators (`compraparcelada`). Every layer gets the resource package, also when it holds one file.

| Found | Goes to |
|---|---|
| `controllers/`, `services/`, `entities/`, `dtos/`, `utils/` | the singular names above, under `model/` where it applies |
| classes loose in `controller/`, `service/`, `repository/`, `model/entity/` | the package of their resource |
| `model/request/`, `model/response/` | `model/dto/<recurso>/`, named `RequestDTO` / `ResponseDTO` |
| packages named after an action or mechanism (`service/registrar`, `service/scheduled`) | the package of the resource they serve |
| record or DTO declared in a service, controller or repository package | `model/dto/<recurso>/` |
| `@RestControllerAdvice` elsewhere | `exceptions/handler/GlobalExceptionHandler` |
| packages with a role the standard does not name (`model/converter`, `security`, `client`) | keep them; the standard is not a reason to lose a meaningful package |

A project deliberately built on ports and adapters (`core/` and `infra/`, or `domain/`, `application/` and `infrastructure/`) is the one case to ask about first: converting it is a change of architecture, not of folders.

### What a move breaks without the compiler noticing

Search for the old package as text in every file type:

- JPQL constructor expressions (`select new br.com...`) and `T(br.com...)` in SpEL
- `@EntityScan`, `@ComponentScan`, `@EnableJpaRepositories`, `scanBasePackages`
- MapStruct `expression = "java(...)"` and `imports`
- logger names in `application.yaml` and `log4j2.xml`
- `mainClass` in `build.gradle.kts`, JaCoCo and Sonar exclusions, reflection by class name
- serialized class names: a Redis cache that stores the type holds the old package, so its entries fail to load after deploy. Say in the final answer that the cache must be cleared
- Flyway Java migrations (`db.migration`, or a `migration/` package set in the locations): never move or rename them

## Invisible callers

Not dead even with zero references:

- `@Bean`, `@Scheduled`, `@EventListener`, `@PostConstruct`, `@ExceptionHandler`, `@KafkaListener`, `@RabbitListener`, controller endpoints, `@Override`
- classes with a stereotype annotation (`@Component`, `@Configuration`, `@RestController`...), `Converter`, `Filter`, JPA `AttributeConverter`
- `<Name>RepositoryImpl`, which Spring Data finds by name
- MapStruct: `default` and `@Named` methods of a mapper are chosen **by type**, with no reference to them in the source. Check the generated implementation in `build/generated/sources/annotationProcessor` before deciding
- entity fields and Lombok getters and setters, used by JPA, Jackson, MapStruct and Specifications by string
- record components of DTOs: they are the API contract
- methods called from Thymeleaf, JSP or Freemarker templates (`${painel.saldoFormatado}`), also as a property without `get`. The script marks a name that shows up in HTML, YAML, XML, SQL or Gradle with ATENÇÃO
- extra methods of a DTO that Jackson serializes (`getX`, `isX`, or annotated with `@JsonProperty`)
- enum constants: they may exist in the database
- a derived repository method used only by a test *is* dead: delete it and its test

## Visibility

- A method called only inside its class: `private`. Do not reduce `@Bean`, endpoints, overrides, or `@Transactional` / `@Cacheable` / `@Async` methods, which the Spring proxy needs to reach.
- `private static` helper in a service, controller, handler, configuration or enum: instance method, with `this::metodo`. `static` stays in `*Util`, Specifications, record factories and their helpers, and `@Named` methods.
- Package-private is right for test classes.

**Extracting a method can silently disable a proxy annotation.** Calling a `@Transactional`, `@Cacheable` or `@Async` method from its own class skips the annotation. When splitting a class, check that such a call did not go from "through the proxy" to "internal", or the reverse. Also look for circular injection between the new services; if two of them need each other, the split is in the wrong place.

## Dependencies in `build.gradle.kts`

Starters, drivers, annotation processors and `runtimeOnly` have no import, so the absence of an import proves nothing by itself. Remove one only when nothing in configuration needs it either, and confirm with a full build, the tests and the application starting.

## Checks

| Stage | Command |
|---|---|
| After every change | `./gradlew classes testClasses` |
| After every stage | `./gradlew test`, with the project's PostgreSQL up |

If the database is not available, say that the tests did not run; do not report the stage as verified.

### Comparing responses

Compilation and "does not throw" tests do not notice a changed value, so compare what the API returns before and after:

1. List every `GET` route in a text file, one per line, with real ids and with more than one period (current month, a past month, a month with no data).
2. Start the original version in the dev profile, on a port nobody is using, with `--spring.cache.type=none`: with the cache on, the second capture could return what the first one stored. Capture:
   `python -I <skill>/scripts/comparar_respostas.py capturar http://localhost:<port> rotas.txt antes/`
3. Stop **your** instance, start the refactored version the same way, capture into `depois/`.
4. `python -I <skill>/scripts/comparar_respostas.py comparar antes/ depois/`

Both captures use the same database, on the same day, with nothing writing in between. Before starting, check what the application does on startup: migrations and jobs triggered by `ApplicationReadyEvent` write to the database. If the only database available is not a development one, do not start the application against it; ask.

`POST`, `PUT` and `DELETE` are outside this comparison. For a write flow that was refactored, add a test that asserts the resulting values, written and passing **before** the change.
