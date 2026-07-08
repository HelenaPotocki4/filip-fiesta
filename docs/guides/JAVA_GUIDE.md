# Java Development Guide

**Language**: Java 17+\
**Last Updated**: February 3, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides Java-specific development patterns, frameworks, and best practices for GitHub Copilot AI agents.

**Target Audience**: GitHub Copilot AI agents working on Java projects

**Related Guides**:

- **Domain Guides** (`docs/domains/`): Testing, Security, Database, Localization, Error Handling, Architecture
- **Universal Patterns**: See main instructions for framework-agnostic patterns

______________________________________________________________________

## Java Ecosystem

### Common Frameworks

- **Web**: Spring Boot, Spring MVC, Jakarta EE, Micronaut, Quarkus
- **Desktop**: JavaFX, Swing
- **ORM**: Hibernate, JPA, MyBatis, jOOQ
- **Testing**: JUnit 5, TestNG, Mockito, AssertJ
- **API**: Spring REST, JAX-RS, gRPC
- **Build Tools**: Maven, Gradle

### Package Management

- **Maven** - XML-based build tool (pom.xml)
- **Gradle** - Groovy/Kotlin DSL build tool (build.gradle)

______________________________________________________________________

## Code Style & Quality

### Java Coding Conventions

```java
// Use PascalCase for classes
// Use camelCase for methods, variables, parameters
// Use UPPER_SNAKE_CASE for constants
// Max line length: 100-120 characters
// Use 4 spaces for indentation

public class OrderService {
    private static final int MAX_RETRY_ATTEMPTS = 3;
    private final OrderRepository orderRepository;
    private final Logger logger = LoggerFactory.getLogger(OrderService.class);
    
    public OrderService(OrderRepository orderRepository) {
        this.orderRepository = orderRepository;
    }
    
    public Order processOrder(Long orderId) throws OrderProcessingException {
        // Method implementation
    }
}
```

### Code Analyzers

- **Checkstyle** - Coding standards
- **PMD** - Code quality
- **SpotBugs** - Bug detection
- **SonarQube** - Comprehensive analysis

______________________________________________________________________

## Testing Patterns

### JUnit 5

```java
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import static org.junit.jupiter.api.Assertions.*;
import static org.assertj.core.api.Assertions.assertThat;

class PriceCalculatorTest {
    private PriceCalculator calculator;
    
    @BeforeEach
    void setUp() {
        calculator = new PriceCalculator();
    }
    
    @Test
    void calculateTotal_withTax_returnsCorrectAmount() {
        // Arrange
        BigDecimal amount = new BigDecimal("100.00");
        BigDecimal taxRate = new BigDecimal("0.20");
        
        // Act
        BigDecimal result = calculator.calculateTotal(amount, taxRate);
        
        // Assert
        assertThat(result).isEqualByComparingTo(new BigDecimal("120.00"));
    }
    
    @ParameterizedTest
    @CsvSource({
        "100.00, 0.20, 120.00",
        "50.00, 0.15, 57.50"
    })
    void calculateTotal_withVariousInputs_returnsExpected(
            String amount, String taxRate, String expected) {
        // Arrange & Act
        BigDecimal result = calculator.calculateTotal(
            new BigDecimal(amount),
            new BigDecimal(taxRate)
        );
        
        // Assert
        assertThat(result).isEqualByComparingTo(new BigDecimal(expected));
    }
}
```

**See**: `docs/domains/TESTING_GUIDE.md` for comprehensive testing patterns

______________________________________________________________________

## Database (JPA/Hibernate)

### Entity Definition

```java
import jakarta.persistence.*;
import java.time.LocalDateTime;
import java.util.List;

@Entity
@Table(name = "users")
public class User {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(nullable = false, unique = true, length = 50)
    private String username;
    
    @Column(nullable = false, unique = true, length = 100)
    private String email;
    
    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private UserRole role = UserRole.USER;
    
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;
    
    @Column(name = "updated_at", nullable = false)
    private LocalDateTime updatedAt;
    
    @OneToMany(mappedBy = "user")
    private List<Order> orders;
    
    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        updatedAt = LocalDateTime.now();
    }
    
    @PreUpdate
    protected void onUpdate() {
        updatedAt = LocalDateTime.now();
    }
    
    // Getters and setters
}

public enum UserRole {
    ADMIN, USER, GUEST
}
```

### Repository Pattern (Spring Data JPA)

```java
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;
import java.util.List;
import java.util.Optional;

@Repository
public interface UserRepository extends JpaRepository<User, Long> {
    Optional<User> findByUsername(String username);
    List<User> findByIsActiveTrue();
    
    @Query("SELECT u FROM User u WHERE u.role = :role")
    List<User> findByRole(UserRole role);
}

@Service
public class UserService {
    private final UserRepository userRepository;
    
    public UserService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }
    
    public User createUser(User user) {
        return userRepository.save(user);
    }
    
    public void deleteUser(Long userId) {
        User user = userRepository.findById(userId)
            .orElseThrow(() -> new NotFoundException("User not found: " + userId));
        
        // Validate before delete
        if (!user.getOrders().isEmpty()) {
            throw new ValidationException("Cannot delete user with existing orders");
        }
        
        userRepository.delete(user);
    }
}
```

**See**: `docs/domains/DATABASE_GUIDE.md` for database design patterns

______________________________________________________________________

## Localization (ResourceBundle)

### Setup

```java
import java.util.Locale;
import java.util.ResourceBundle;

public class LocalizationService {
    private final ResourceBundle messages;
    
    public LocalizationService(Locale locale) {
        this.messages = ResourceBundle.getBundle("messages", locale);
    }
    
    public String getMessage(String key) {
        return messages.getString(key);
    }
    
    public String getMessage(String key, Object... params) {
        String message = messages.getString(key);
        return String.format(message, params);
    }
}

// messages.properties (English)
// error.user.not_found=User not found: {0}

// messages_es.properties (Spanish)
// error.user.not_found=Usuario no encontrado: {0}
```

**See**: `docs/domains/LOCALIZATION_GUIDE.md` for localization patterns

______________________________________________________________________

## Error Handling

### Custom Exceptions

```java
public class ApplicationException extends Exception {
    public ApplicationException(String message) {
        super(message);
    }
    
    public ApplicationException(String message, Throwable cause) {
        super(message, cause);
    }
}

public class NotFoundException extends ApplicationException {
    public NotFoundException(String message) {
        super(message);
    }
}

public class ValidationException extends ApplicationException {
    public ValidationException(String message) {
        super(message);
    }
}
```

### Global Exception Handler (Spring Boot)

```java
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class GlobalExceptionHandler {
    private static final Logger logger = LoggerFactory.getLogger(GlobalExceptionHandler.class);
    
    @ExceptionHandler(NotFoundException.class)
    public ResponseEntity<ErrorResponse> handleNotFound(NotFoundException ex) {
        logger.warn("Resource not found: {}", ex.getMessage());
        return ResponseEntity.status(HttpStatus.NOT_FOUND)
            .body(new ErrorResponse(ex.getMessage()));
    }
    
    @ExceptionHandler(ValidationException.class)
    public ResponseEntity<ErrorResponse> handleValidation(ValidationException ex) {
        logger.warn("Validation failed: {}", ex.getMessage());
        return ResponseEntity.badRequest()
            .body(new ErrorResponse(ex.getMessage()));
    }
    
    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleGeneric(Exception ex) {
        logger.error("Unhandled exception", ex);
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
            .body(new ErrorResponse("An error occurred"));
    }
}
```

**See**: `docs/domains/ERROR_HANDLING_GUIDE.md` for error handling patterns

______________________________________________________________________

## Security

### Spring Security

```java
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
@EnableWebSecurity
public class SecurityConfig {
    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/api/admin/**").hasRole("ADMIN")
                .requestMatchers("/api/users/**").authenticated()
                .requestMatchers("/api/public/**").permitAll()
                .anyRequest().authenticated()
            )
            .formLogin(Customizer.withDefaults())
            .httpBasic(Customizer.withDefaults());
        
        return http.build();
    }
}
```

### Method-Level Security

```java
import org.springframework.security.access.prepost.PreAuthorize;

@RestController
@RequestMapping("/api/users")
public class UserController {
    @PreAuthorize("hasRole('ADMIN')")
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteUser(@PathVariable Long id) {
        userService.deleteUser(id);
        return ResponseEntity.noContent().build();
    }
}
```

**See**: `docs/domains/SECURITY_GUIDE.md` for security patterns

______________________________________________________________________

## Quick Reference

**Common Commands**:

```bash
# Maven
mvn clean install
mvn spring-boot:run
mvn test
mvn package

# Gradle
gradle build
gradle bootRun
gradle test
gradle jar

# Create Spring Boot project
mvn archetype:generate -DgroupId=com.example -DartifactId=myapp
```

______________________________________________________________________

**Navigation**: [← Back to Languages](./README.md) | [↑ Main Instructions](../../.github/copilot-instructions.md) | [→ Domain Guides](../domains/)

**Last Updated**: February 3, 2026
