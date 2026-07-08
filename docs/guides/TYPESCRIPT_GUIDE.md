# TypeScript/JavaScript Development Guide

**Language**: TypeScript 5.0+ / ES2023+\
**Last Updated**: February 3, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides TypeScript/JavaScript-specific development patterns, frameworks, and best practices for GitHub Copilot AI agents.

**Target Audience**: GitHub Copilot AI agents working on TypeScript/JavaScript projects

**Related Guides**:

- **Domain Guides** (`docs/domains/`): Testing, Security, Database, Localization, Error Handling, Architecture
- **Universal Patterns**: See main instructions for framework-agnostic patterns

______________________________________________________________________

## TypeScript/JavaScript Ecosystem

### Common Frameworks

- **Frontend**: React, Angular, Vue.js, Svelte
- **Backend**: Node.js, Express, NestJS, Fastify
- **Full-Stack**: Next.js, Nuxt.js, Remix
- **Desktop**: Electron, Tauri
- **Mobile**: React Native, Ionic
- **Testing**: Jest, Vitest, Mocha, Jasmine
- **ORM**: Prisma, TypeORM, Sequelize, Drizzle

### Package Management

- **npm** - Node Package Manager (package.json)
- **yarn** - Fast, reliable package manager
- **pnpm** - Efficient disk space package manager
- **bun** - All-in-one JavaScript runtime and package manager

______________________________________________________________________

## Code Style & Quality

### TypeScript Configuration

```json
// tsconfig.json
{
  "compilerOptions": {
    "target": "ES2023",
    "module": "ESNext",
    "lib": ["ES2023"],
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "resolveJsonModule": true,
    "declaration": true,
    "declarationMap": true,
    "sourceMap": true,
    "outDir": "./dist",
    "rootDir": "./src"
  },
  "include": ["src/**/*"],
  "exclude": ["node_modules", "dist"]
}
```

### Code Style

```typescript
// Use camelCase for variables and functions
// Use PascalCase for classes and interfaces
// Use UPPER_SNAKE_CASE for constants
// Max line length: 100-120 characters
// Use 2 spaces for indentation

interface User {
  id: number;
  username: string;
  email: string;
  role: UserRole;
  createdAt: Date;
  updatedAt: Date;
}

enum UserRole {
  Admin = 'admin',
  User = 'user',
  Guest = 'guest',
}

class UserService {
  private readonly userRepository: UserRepository;
  
  constructor(userRepository: UserRepository) {
    this.userRepository = userRepository;
  }
  
  async getUser(id: number): Promise<User> {
    const user = await this.userRepository.findById(id);
    if (!user) {
      throw new NotFoundException(`User not found: ${id}`);
    }
    return user;
  }
}
```

### Code Analyzers

- **ESLint** - Pluggable linting utility
- **Prettier** - Code formatter
- **TypeScript Compiler** - Type checking
- **SonarJS** - Code quality

**Configuration (.eslintrc.json)**:

```json
{
  "extends": [
    "eslint:recommended",
    "plugin:@typescript-eslint/recommended",
    "prettier"
  ],
  "parser": "@typescript-eslint/parser",
  "plugins": ["@typescript-eslint"],
  "rules": {
    "@typescript-eslint/explicit-function-return-type": "warn",
    "@typescript-eslint/no-unused-vars": "error",
    "@typescript-eslint/no-explicit-any": "error"
  }
}
```

______________________________________________________________________

## Testing Patterns

### Jest

```typescript
import { describe, it, expect, beforeEach } from '@jest/globals';
import { PriceCalculator } from './PriceCalculator';

describe('PriceCalculator', () => {
  let calculator: PriceCalculator;
  
  beforeEach(() => {
    calculator = new PriceCalculator();
  });
  
  it('should calculate total with tax correctly', () => {
    // Arrange
    const amount = 100;
    const taxRate = 0.20;
    
    // Act
    const result = calculator.calculateTotal(amount, taxRate);
    
    // Assert
    expect(result).toBe(120);
  });
  
  it.each([
    [100, 0.20, 120],
    [50, 0.15, 57.50],
  ])('calculateTotal(%i, %f) should equal %f', (amount, taxRate, expected) => {
    expect(calculator.calculateTotal(amount, taxRate)).toBe(expected);
  });
});
```

**See**: `docs/domains/TESTING_GUIDE.md` for comprehensive testing patterns

______________________________________________________________________

## Database (Prisma)

### Schema Definition

```prisma
// schema.prisma
generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

model User {
  id        Int      @id @default(autoincrement())
  username  String   @unique @db.VarChar(50)
  email     String   @unique @db.VarChar(100)
  role      UserRole @default(USER)
  createdAt DateTime @default(now()) @map("created_at")
  updatedAt DateTime @updatedAt @map("updated_at")
  
  orders    Order[]
  
  @@map("users")
}

enum UserRole {
  ADMIN
  USER
  GUEST
}

model Order {
  id        Int      @id @default(autoincrement())
  userId    Int      @map("user_id")
  total     Decimal  @db.Decimal(10, 2)
  createdAt DateTime @default(now()) @map("created_at")
  
  user      User     @relation(fields: [userId], references: [id])
  
  @@map("orders")
}
```

### Repository Pattern

```typescript
import { PrismaClient } from '@prisma/client';

export class UserRepository {
  constructor(private prisma: PrismaClient) {}
  
  async findById(id: number): Promise<User | null> {
    return this.prisma.user.findUnique({
      where: { id },
    });
  }
  
  async findActiveUsers(): Promise<User[]> {
    return this.prisma.user.findMany({
      where: { isActive: true },
    });
  }
  
  async create(user: Omit<User, 'id' | 'createdAt' | 'updatedAt'>): Promise<User> {
    return this.prisma.user.create({
      data: user,
    });
  }
  
  async delete(id: number): Promise<void> {
    // Validate before delete
    const orderCount = await this.prisma.order.count({
      where: { userId: id },
    });
    
    if (orderCount > 0) {
      throw new ValidationException('Cannot delete user with existing orders');
    }
    
    await this.prisma.user.delete({
      where: { id },
    });
  }
}
```

**See**: `docs/domains/DATABASE_GUIDE.md` for database design patterns

______________________________________________________________________

## Localization (i18next)

### Setup

```typescript
import i18next from 'i18next';

i18next.init({
  lng: 'en',
  resources: {
    en: {
      translation: {
        'error.user_not_found': 'User not found: {{id}}',
        'message.user_created': 'User created successfully',
      },
    },
    es: {
      translation: {
        'error.user_not_found': 'Usuario no encontrado: {{id}}',
        'message.user_created': 'Usuario creado exitosamente',
      },
    },
  },
});

// Usage
function createUser(username: string): User {
  const existing = findUserByUsername(username);
  if (existing) {
    throw new Error(i18next.t('error.user_already_exists'));
  }
  
  const user = saveUser({ username });
  console.log(i18next.t('message.user_created'));
  return user;
}
```

**See**: `docs/domains/LOCALIZATION_GUIDE.md` for localization patterns

______________________________________________________________________

## Error Handling

### Custom Error Classes

```typescript
export class ApplicationError extends Error {
  constructor(message: string, public statusCode: number = 500) {
    super(message);
    this.name = this.constructor.name;
    Error.captureStackTrace(this, this.constructor);
  }
}

export class NotFoundException extends ApplicationError {
  constructor(message: string) {
    super(message, 404);
  }
}

export class ValidationException extends ApplicationError {
  constructor(message: string) {
    super(message, 400);
  }
}
```

### Error Handling Middleware (Express)

```typescript
import { Request, Response, NextFunction } from 'express';
import { logger } from './logger';

export function errorHandler(
  err: Error,
  req: Request,
  res: Response,
  next: NextFunction
) {
  logger.error('Unhandled error:', err);
  
  if (err instanceof ApplicationError) {
    return res.status(err.statusCode).json({
      error: err.message,
    });
  }
  
  res.status(500).json({
    error: 'An internal server error occurred',
  });
}

// Use in Express app
app.use(errorHandler);
```

**See**: `docs/domains/ERROR_HANDLING_GUIDE.md` for error handling patterns

______________________________________________________________________

## Security

### JWT Authentication (Express)

```typescript
import jwt from 'jsonwebtoken';
import { Request, Response, NextFunction } from 'express';

interface JwtPayload {
  userId: number;
  role: string;
}

export function authenticateToken(req: Request, res: Response, next: NextFunction) {
  const authHeader = req.headers['authorization'];
  const token = authHeader && authHeader.split(' ')[1];
  
  if (!token) {
    return res.sendStatus(401);
  }
  
  jwt.verify(token, process.env.JWT_SECRET!, (err, decoded) => {
    if (err) return res.sendStatus(403);
    req.user = decoded as JwtPayload;
    next();
  });
}

// RBAC Middleware
export function requireRole(role: string) {
  return (req: Request, res: Response, next: NextFunction) => {
    if (!req.user || req.user.role !== role) {
      return res.sendStatus(403);
    }
    next();
  };
}

// Usage
app.delete('/api/users/:id', authenticateToken, requireRole('admin'), async (req, res) => {
  await userService.deleteUser(parseInt(req.params.id));
  res.sendStatus(204);
});
```

**See**: `docs/domains/SECURITY_GUIDE.md` for security patterns

______________________________________________________________________

## Quick Reference

**Common Commands**:

```bash
# npm
npm init
npm install express
npm run dev
npm test
npm run build

# pnpm (faster)
pnpm install
pnpm dev
pnpm test

# TypeScript
tsc                    # Compile
tsc --watch            # Watch mode
ts-node src/index.ts   # Run TS directly

# Testing
npm test               # Run Jest
npm run test:watch     # Watch mode
npm run test:coverage  # Coverage report
```

**Project Structure**:

```
myproject/
├── src/
│   ├── controllers/   # Route handlers
│   ├── services/      # Business logic
│   ├── models/        # Data models
│   ├── repositories/  # Data access
│   ├── middleware/    # Express middleware
│   ├── utils/         # Utilities
│   └── index.ts       # Entry point
├── tests/             # Test files
├── dist/              # Compiled output
├── package.json
├── tsconfig.json
└── README.md
```

______________________________________________________________________

**Navigation**: [← Back to Languages](./README.md) | [↑ Main Instructions](../../.github/copilot-instructions.md) | [→ Domain Guides](../domains/)

**Last Updated**: February 3, 2026
