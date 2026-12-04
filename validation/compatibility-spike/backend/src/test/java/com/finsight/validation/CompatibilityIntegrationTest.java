package com.finsight.validation;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.web.reactive.server.WebTestClient;
import org.springframework.cloud.gateway.route.RouteLocator;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class CompatibilityIntegrationTest {

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    RabbitTemplate rabbitTemplate;

    @Autowired
    WebTestClient webTestClient;

    @Autowired
    RouteLocator routeLocator;

    @Test
    void gatewayStartsAndExposesHealthEndpoint() {
        webTestClient.get()
                .uri("/actuator/health")
                .exchange()
                .expectStatus().isOk()
                .expectBody()
                .jsonPath("$.status").isEqualTo("UP");
    }

    @Test
    void gatewayRouteConfigurationLoads() {
        assertThat(routeLocator.getRoutes().collectList().block())
                .extracting("id")
                .contains("compatibility-probe");
    }

    @Test
    void flywayMigrationRunsAgainstPostgresql() {
        Integer rows = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM compatibility_probe WHERE probe_name = ?",
                Integer.class,
                "spring-boot-4.2-postgresql-18-flyway");
        assertThat(rows).isEqualTo(1);
    }

    @Test
    void rabbitMqCanPublishAndConsume() {
        String queue = "finsight.compatibility.probe";
        String payload = "spring-boot-4.2-rabbitmq-4";
        rabbitTemplate.convertAndSend(queue, payload);
        Object received = rabbitTemplate.receiveAndConvert(queue, 5_000);
        assertThat(received).isEqualTo(payload);
    }
}
