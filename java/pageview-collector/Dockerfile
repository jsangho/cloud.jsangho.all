# 빌드와 실행을 나눈다 — 실행 이미지에는 JRE와 jar 하나만 남는다.
FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /src
COPY pom.xml .
RUN mvn -q -B dependency:go-offline
COPY src ./src
RUN mvn -q -B package

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /src/target/pageview-collector.jar ./pageview-collector.jar
ENTRYPOINT ["java", "-jar", "/app/pageview-collector.jar"]
