# Clean Architecture mode

Read this file only when the user asked for Clean Architecture in the current request, or when the project already has the `core/` + `infra/` layout. In every other case the Spring MVC layout of `SKILL.md` applies.

The model comes from the user's FIAP phase 2 project, V2-RestauranteAPI, whose architecture the professor reviewed and approved. It was analysed file by file and everything needed is recorded here: do not go back to GitHub to look at it.

**The architecture comes from this file; the code conventions come from `SKILL.md`.** SOLID, visibility, DTO names, routes, error shape, code style, field order and `build.gradle.kts` groups are the same in both modes. Only what this file states differently changes.

## Layout

This is the folder structure of V2-RestauranteAPI, and the user asked for it to be followed exactly. Do not rename a folder, add a level, merge two of them or move a class to another one. A folder appears when its first class does.

```
<base package>/
  <Projeto>Application.java
  core/                                     business, without Spring
    domain/<recurso>/                       <Recurso>
    usecase/<recurso>/                      <Recurso>AbstractUseCase, only when use cases share steps
      atualizar/                            Atualizar<Recurso>UseCase
      criar/                                Criar<Recurso>UseCase
      deletar/                              Deletar<Recurso>UseCase
      listar/                               Listar<Recurso>UseCase, for the collection and for one item
    gateway/<recurso>/                      <Recurso>Gateway, interface
    controller/<recurso>/                   <Recurso>Controller, plain class
    dto/<recurso>/                          <Recurso>DTO, what the core returns
    dto/response/                           responses shared by several resources, when there are any
    enums/
    exceptions/                             one exception per business failure
  infra/                                    everything that knows a framework
    controller/
      web/<recurso>/                        <Recurso>WebController + <Recurso>Docs
      dto/<recurso>/                        <Recurso>Request and <Recurso>Response
    adapter/
      database/entity/<recurso>/            <Recurso>Entity
      database/repository/<recurso>/        <Recurso>Repository
      gateway/<recurso>/                    <Recurso>JpaGateway
      mapper/<recurso>/                     <Recurso>Mapper
    config/                                 DataBaseConfig, SwaggerConfig, security
      bean/<recurso>/                       <Recurso>Bean
    handler/                                GlobalExceptionHandler
      dto/                                  ErrorResponse
```

When the user or a course speaks of `domain`, `application` and `infrastructure`, these are the same layers under other names:

| Usual name | Here |
|---|---|
| `domain` | `core/domain`, `core/enums`, `core/exceptions` |
| `application` | `core/usecase`, `core/gateway`, `core/controller`, `core/dto` |
| `infrastructure` and `presentation` | `infra` |

The folders are always `core/` and `infra/`, also when the user says "domain, application, infrastructure" while asking for Clean Architecture. The one exception is a project that already exists with other names.

An operation beyond the four gets its own folder beside them, with the verb of the business (`usecase/pedido/cancelar/CancelarPedidoUseCase`). There is no `util/` in this mode: a function about one object is a method of that domain object, and a step shared by use cases goes to the abstract use case.

## The dependency rule

`infra` depends on `core`. `core` never depends on `infra`, nor on any framework. In `core` the only imports allowed are the JDK, `core` itself and Lombok (`@Getter`, `@RequiredArgsConstructor`, `@Slf4j`). No `@Service`, `@Component`, `@Transactional`, `@Entity`, `HttpStatus`, `ResponseEntity`, `Page`, `PasswordEncoder` or Swagger annotation.

Check it before finishing. The command must print nothing:

```bash
grep -rnE '^import' <base package>/core --include=*.java | grep -vE 'import (static )?(java\.|lombok\.|<base package with dots>\.core\.)'
```

Inside `core`: `domain` knows only `domain`, `enums` and `exceptions`. `gateway` knows `domain`. `dto` knows `domain`. `usecase` knows all of those. `controller` knows `usecase`, `domain` and `dto`.

## What goes in each folder, and what does not

| Folder | Holds | Does not hold |
|---|---|---|
| `core/domain` | The business object: data, the rules that depend only on it, and the refusal to exist in an invalid state | JPA, JSON, access to a gateway, setters |
| `core/usecase` | One operation of the business per class, through the method `executar`. Rules that need stored data | HTTP, SQL, Spring, JPA entities, a second operation |
| `core/gateway` | The interface of what the core needs from outside: database, e-mail, another API, clock, password hash | Implementation, `JpaRepository`, `Pageable`, technology in the name |
| `core/controller` | The entry door of the core for one resource. Receives domain, calls the use case, returns the DTO | `@RestController`, `ResponseEntity`, any `if` |
| `core/dto` | What the core returns, and records passed between use cases | Request bodies, HTTP status codes, Swagger annotations |
| `infra/controller/web` | Routes, status codes, Swagger, conversion of the request to domain through the mapper | Business rules, access to a gateway or repository |
| `infra/controller/dto` | The body and filters that enter, and the response that leaves | Rules, Bean Validation |
| `infra/adapter/database` | JPA entities and Spring Data repositories | Rules |
| `infra/adapter/gateway` | The implementation of each gateway | Rules; it only converts and delegates |
| `infra/adapter/mapper` | Request to domain, DTO to response, entity to domain, domain to entity | Default values, uppercase, decisions |
| `infra/config/bean` | The assembly of use cases and core controllers | Logic |
| `infra/handler` | The conversion of exceptions to HTTP | Rules |

A creation request travels this way:

```
RestauranteWebController  Request -> domain, and DTO -> Response on the way back (RestauranteMapper)
  RestauranteController   chooses the use case
    CriarRestauranteUseCase   checks the rules, calls the gateway
      RestauranteGateway          interface, in core
      RestauranteJpaGateway       domain -> entity, repository, entity -> domain
```

## A resource from end to end

### Domain

The constructor validates, so an invalid object never exists. `criar` is the named factory for a new object. `atualizar` returns a new instance. A question the object can answer about itself is a method of its own (`pertenceAoUsuario`), not an `if` over its getters in the use case.

`core/domain/restaurante/Restaurante.java`

```java
@Slf4j
@Getter
public class Restaurante {

    private final UUID id;
    private final String nome;
    private final UUID idUsuario;
    private final LocalTime horaAbertura;
    private final LocalTime horaFechamento;

    public Restaurante(UUID id, String nome, UUID idUsuario, LocalTime horaAbertura, LocalTime horaFechamento) {
        validarNome(nome);
        validarHorarioFuncionamento(horaAbertura, horaFechamento);

        this.id = id;
        this.nome = nome;
        this.idUsuario = idUsuario;
        this.horaAbertura = horaAbertura;
        this.horaFechamento = horaFechamento;
    }

    public static Restaurante criar(String nome, UUID idUsuario, LocalTime horaAbertura, LocalTime horaFechamento) {
        return new Restaurante(null, nome, idUsuario, horaAbertura, horaFechamento);
    }

    public Restaurante atualizar(Restaurante dados) {
        return new Restaurante(id, dados.nome, idUsuario, dados.horaAbertura, dados.horaFechamento);
    }

    public boolean pertenceAoUsuario(UUID idUsuario) {
        return this.idUsuario.equals(idUsuario);
    }

    private void validarNome(String nome) {
        if (nome == null || nome.isBlank()) {
            log.error("O nome do restaurante é obrigatório!");
            throw new RestauranteInvalidoException("O nome do restaurante é obrigatório!");
        }
    }

    private void validarHorarioFuncionamento(LocalTime horaAbertura, LocalTime horaFechamento) {
        if (!horaAbertura.isBefore(horaFechamento)) {
            log.error("A hora de abertura deve ser anterior à de fechamento!");
            throw new RestauranteInvalidoException("A hora de abertura deve ser anterior à de fechamento!");
        }
    }
}
```

This is the one difference from `Validation belongs to the frontend`: in this mode the domain protects itself, as in the reference project. The rest of that section stays: no Bean Validation on the `Request`, and the frontend still validates before sending.

### Gateway

Named after what the business asks for. `save` returns the saved object, so the use case can answer with the generated id.

`core/gateway/restaurante/RestauranteGateway.java`

```java
public interface RestauranteGateway {

    List<Restaurante> findAll();

    void deleteById(UUID id);

    Optional<Restaurante> findById(UUID id);

    Restaurante save(Restaurante restaurante);
}
```

### DTO

The core returns `<Recurso>DTO` and does not know the API contract. The web controller turns it into `<Recurso>Response`, so the three names of `SKILL.md` keep their meaning here: `Request` enters, `DTO` travels inside, `Response` leaves. The conversion from domain lives in one place, the record's factory, instead of being repeated in each use case.

`core/dto/restaurante/RestauranteDTO.java`

```java
public record RestauranteDTO(

        UUID id,

        String nome,

        LocalTime horaAbertura,

        LocalTime horaFechamento

) {

    public static RestauranteDTO de(Restaurante restaurante) {
        return new RestauranteDTO(
                restaurante.getId(),
                restaurante.getNome(),
                restaurante.getHoraAbertura(),
                restaurante.getHoraFechamento());
    }
}
```

### Use cases

The logs of the `Logging` section of `SKILL.md` go here, in the use case and its abstract class. The domain logs only the `log.error` before its own `throw`, and the adapters, only external systems. The core controller and the web controller do not log.

When two or more use cases of a resource share steps, the steps go to an abstract class in the resource package. Its fields and methods are `protected`, because only the subclasses use them. A use case that shares nothing does not extend it: it is a plain class with `@RequiredArgsConstructor`.

`core/usecase/restaurante/RestauranteAbstractUseCase.java`

```java
@Slf4j
@RequiredArgsConstructor
public abstract class RestauranteAbstractUseCase {

    protected final RestauranteGateway restauranteGateway;

    protected Restaurante buscarRestaurante(UUID id) {
        return restauranteGateway.findById(id).orElseThrow(() -> {
            log.error("Restaurante não encontrado! - ID: [{}]", id);
            return new RestauranteNaoEncontradoException("Restaurante não encontrado!");
        });
    }

    protected void validarDono(Restaurante restaurante, UUID idUsuario) {
        if (!restaurante.pertenceAoUsuario(idUsuario)) {
            log.error("O usuário não é o dono do restaurante! - Usuário: [{}]", idUsuario);
            throw new UsuarioNaoDonoException("Somente o dono pode alterar o restaurante!");
        }
    }
}
```

`core/usecase/restaurante/criar/CriarRestauranteUseCase.java`

```java
@Slf4j
@RequiredArgsConstructor
public class CriarRestauranteUseCase {

    private final RestauranteGateway restauranteGateway;

    public RestauranteDTO executar(Restaurante restaurante) {
        log.info("Salvando o restaurante... - Usuário: [{}]", restaurante.getIdUsuario());

        var salvo = restauranteGateway.save(restaurante);
        log.info("Restaurante salvo! - ID: [{}]", salvo.getId());

        return RestauranteDTO.de(salvo);
    }
}
```

`core/usecase/restaurante/atualizar/AtualizarRestauranteUseCase.java`

```java
@Slf4j
public class AtualizarRestauranteUseCase extends RestauranteAbstractUseCase {

    public AtualizarRestauranteUseCase(RestauranteGateway restauranteGateway) {
        super(restauranteGateway);
    }

    public RestauranteDTO executar(UUID id, Restaurante dados) {
        log.info("Atualizando o restaurante... - ID: [{}] - Usuário: [{}]", id, dados.getIdUsuario());

        var restaurante = buscarRestaurante(id);
        validarDono(restaurante, dados.getIdUsuario());

        return RestauranteDTO.de(restauranteGateway.save(restaurante.atualizar(dados)));
    }
}
```

The class name starts with the verb: `CriarRestauranteUseCase`, not `RestauranteCriarUseCase`. `Listar<Recurso>UseCase` answers both reads, as in the reference project: `executar()` returns the collection and `executar(UUID id)` returns one item. It is the only use case with more than one `executar`.

### Core controller

`core/controller/restaurante/RestauranteController.java`

```java
@RequiredArgsConstructor
public class RestauranteController {

    private final CriarRestauranteUseCase criarRestauranteUseCase;
    private final AtualizarRestauranteUseCase atualizarRestauranteUseCase;

    public RestauranteDTO salvar(Restaurante restaurante) {
        return criarRestauranteUseCase.executar(restaurante);
    }

    public RestauranteDTO atualizar(UUID id, Restaurante restaurante) {
        return atualizarRestauranteUseCase.executar(id, restaurante);
    }
}
```

### Web controller

The name carries `Web` to tell it from the core controller. Method names, order, routes and the `*Docs` interface with the mappings and Swagger follow `Controllers and routes` in `SKILL.md`.

`infra/controller/web/restaurante/RestauranteWebController.java`

```java
@RestController
@RequiredArgsConstructor
@RequestMapping("/v1/restaurantes")
public class RestauranteWebController implements RestauranteDocs {

    private final RestauranteController restauranteController;

    @Override
    public ResponseEntity<RestauranteResponse> salvarRestaurante(RestauranteRequest restauranteRequest) {
        var restauranteDTO = restauranteController.salvar(RestauranteMapper.toDomain(restauranteRequest));
        return ResponseEntity.status(HttpStatus.CREATED).body(RestauranteMapper.toResponse(restauranteDTO));
    }

    @Override
    public ResponseEntity<RestauranteResponse> atualizarRestaurante(UUID id, RestauranteRequest restauranteRequest) {
        var restauranteDTO = restauranteController.atualizar(id, RestauranteMapper.toDomain(restauranteRequest));
        return ResponseEntity.ok(RestauranteMapper.toResponse(restauranteDTO));
    }
}
```

### Adapters

The mapper is a utility class with a private constructor and `static` methods, written by hand, because the domain is built through its constructor and factories. Do not add MapStruct in this mode unless the project already uses it.

`infra/adapter/mapper/restaurante/RestauranteMapper.java`

```java
public final class RestauranteMapper {

    private RestauranteMapper() {
    }

    public static Restaurante toDomain(RestauranteRequest request) {
        return Restaurante.criar(request.nome(), request.idUsuario(), request.horaAbertura(), request.horaFechamento());
    }

    public static Restaurante toDomain(RestauranteEntity entity) {
        return new Restaurante(
                entity.getId(),
                entity.getNome(),
                entity.getIdUsuario(),
                entity.getHoraAbertura(),
                entity.getHoraFechamento());
    }

    public static RestauranteResponse toResponse(RestauranteDTO restauranteDTO) {
        return new RestauranteResponse(
                restauranteDTO.id(),
                restauranteDTO.nome(),
                restauranteDTO.horaAbertura(),
                restauranteDTO.horaFechamento());
    }

    public static RestauranteEntity toEntity(Restaurante restaurante) {
        var entity = new RestauranteEntity();

        entity.setId(restaurante.getId());
        entity.setNome(restaurante.getNome());
        entity.setIdUsuario(restaurante.getIdUsuario());
        entity.setHoraAbertura(restaurante.getHoraAbertura());
        entity.setHoraFechamento(restaurante.getHoraFechamento());

        return entity;
    }
}
```

The gateway implementation carries the technology in its name (`RestauranteJpaGateway`, `EmailSmtpGateway`) and is the only one that touches the repository.

`infra/adapter/gateway/restaurante/RestauranteJpaGateway.java`

```java
@Component
@RequiredArgsConstructor
public class RestauranteJpaGateway implements RestauranteGateway {

    private final RestauranteRepository restauranteRepository;

    @Override
    @Transactional(readOnly = true)
    public List<Restaurante> findAll() {
        return restauranteRepository.findAll()
                .stream()
                .map(RestauranteMapper::toDomain)
                .toList();
    }

    @Override
    @Transactional
    public void deleteById(UUID id) {
        restauranteRepository.deleteById(id);
    }

    @Override
    @Transactional(readOnly = true)
    public Optional<Restaurante> findById(UUID id) {
        return restauranteRepository.findById(id).map(RestauranteMapper::toDomain);
    }

    @Override
    @Transactional
    public Restaurante save(Restaurante restaurante) {
        return RestauranteMapper.toDomain(restauranteRepository.save(RestauranteMapper.toEntity(restaurante)));
    }
}
```

`save` rebuilds the entity from the domain, so a column that the domain does not carry is written as `null`. Either the domain carries it, or the column is marked `updatable = false` in the entity, as `data_criacao` is.

### Beans

The core has no stereotype annotation, so Spring learns about its classes here, in one `@Configuration` per resource.

`infra/config/bean/restaurante/RestauranteBean.java`

```java
@Configuration
public class RestauranteBean {

    @Bean
    public CriarRestauranteUseCase criarRestauranteUseCase(RestauranteGateway restauranteGateway) {
        return new CriarRestauranteUseCase(restauranteGateway);
    }

    @Bean
    public AtualizarRestauranteUseCase atualizarRestauranteUseCase(RestauranteGateway restauranteGateway) {
        return new AtualizarRestauranteUseCase(restauranteGateway);
    }

    @Bean
    public RestauranteController restauranteController(CriarRestauranteUseCase criarRestauranteUseCase, AtualizarRestauranteUseCase atualizarRestauranteUseCase) {
        return new RestauranteController(criarRestauranteUseCase, atualizarRestauranteUseCase);
    }
}
```

## Transactions

`@Transactional` sits on the gateway implementation, since the core cannot import Spring. Each gateway call is then its own transaction, which is enough when the use case writes once.

A use case that writes more than once must do it in a single transaction, or a failure in the second write leaves the first one saved. The core asks for that through a gateway too:

`core/gateway/transacao/TransacaoGateway.java`

```java
public interface TransacaoGateway {

    <T> T executar(Supplier<T> acao);
}
```

`infra/adapter/gateway/transacao/TransacaoSpringGateway.java`

```java
@Component
@RequiredArgsConstructor
public class TransacaoSpringGateway implements TransacaoGateway {

    private final TransactionTemplate transactionTemplate;

    @Override
    public <T> T executar(Supplier<T> acao) {
        return transactionTemplate.execute(status -> acao.get());
    }
}
```

The use case wraps its writes in `transacaoGateway.executar(() -> ...)`, and the gateways called inside join that transaction. Create this gateway only when a use case needs it. The reference project does not have it, because all of its use cases write once.

## Errors

The exceptions live in `core/exceptions` and the handler in `infra/handler`, with `ErrorResponse` in `infra/handler/dto`. Everything else follows `The exception package` in `SKILL.md`: one `RuntimeException` per failure, without status codes, and one handler method per type.

## Tests

The model of `SKILL.md` stays (`@SpringBootTest`, real PostgreSQL, rollback, no mocks). The test packages follow the kind of class, without repeating `core` and `infra`:

```
src/test/java/<base package>/
  config/                      AbstractTest, AbstractControllerTest, TestDataBaseConfig
  domain/<recurso>/            <Recurso>Test
  usecase/<recurso>/           one class per use case
  controller/<recurso>/        <Recurso>WebControllerTest
  repository/<recurso>/        <Recurso>RepositoryTest
```

Here the rules are asserted too, not only the success:

- **Domain:** one test for the valid object, one per validation with `Assertions.assertThrows`, and one per question the object answers (`pertenceAoUsuarioTest`, `naoPertenceAoUsuarioTest`).
- **Use case:** `executarTest` for the success, and one test per rule that refuses, named after the situation: `executarComUsuarioNaoDonoTest`, `executarComRestauranteInexistenteTest`.

## What not to copy from the reference project

These are points of V2-RestauranteAPI that work against the model or against decisions the user made later. The text above already corrects them. None of them changes the folder structure.

- **HTTP inside the core.** `MensagemSucessoResponse` carries 200 and 201 from the use case. The status belongs to the web controller.
- **`save` returning `void`**, which keeps the caller from knowing the created id.
- **Partial objects that skip validation**, such as `new Usuario(id)` and `new Restaurante(id)`, created only to carry an id. Pass the id itself. They hide bugs: in the partial update of a user, a missing type becomes `new TipoUsuario(null)`, which is not `null`, so the "field not sent" check never sees it.
- **Decisions in the mapper**, such as `toUpperCase()` and the default status. They belong to the domain.
- **The same DTO assembly repeated** in several `Listar` methods, and the same query run twice to check whether it is empty.
- **The user id coming in the body** to prove ownership. With login, it comes from the session or token.
- **`IllegalArgumentException` in one domain and `RegraDeNegocioException` in the others.** One named exception per failure.
- **Bean Validation** on requests and entities, the `E` prefix in enums (`ETipoUsuario`), singular routes (`/v1/restaurante`) and `buscar` for a collection.
- **`.env` in the repository** and MapStruct and Mockito declared without being used.

## Adding a resource

1. Migration, with the constraints
2. Domain and its exceptions
3. Gateway interface
4. DTO and use cases
5. Core controller
6. Entity, repository, mapper and gateway implementation
7. Beans
8. Request, Response, `*Docs` and web controller
9. Handler methods for the new exceptions
10. Tests and seed rows

## Checklist

- [ ] The command in `The dependency rule` prints nothing
- [ ] The folders are exactly those of `Layout`, with nothing renamed, added or merged
- [ ] Each use case has one reason to exist and is called through `executar`
- [ ] No HTTP status, `ResponseEntity` or JPA entity in `core`
- [ ] Every use case and core controller has its bean in `infra/config/bean`
- [ ] A use case that writes more than once uses `TransacaoGateway`
- [ ] The mapper only converts
- [ ] Domain and use case tests cover the refusals, not only the success
- [ ] The checklist of `SKILL.md` was followed for everything not listed here
