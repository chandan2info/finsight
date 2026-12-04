package com.finsight.validation;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.cloud.gateway.route.RouteLocator;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class CompatibilityIntegrationTest {

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    RabbitTemplate rabbitTemplate;

    @LocalServerPort
    int port;

    @Autowired
    RouteLocator routeLocator;

    @Test
    void gatewayStartsAndExposesHealthEndpoint() throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/actuator/health"))
                .GET()
                .build();
        HttpResponse<String> response = HttpClient.newHttpClient()
                .send(request, HttpResponse.BodyHandlers.ofString());
        assertThat(response.statusCode()).isEqualTo(200);
        assertThat(response.body()).contains("\"status\":\"UP\"");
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
                "spring-boot-4.1.3-postgresql-17.12-flyway");
        assertThat(rows).isEqualTo(1);
    }

    @Test
    void rabbitMqCanPublishAndConsume() {
        String queue = "finsight.compatibility.probe";
        String payload = "spring-boot-4.1.3-rabbitmq-4.4";
        rabbitTemplate.convertAndSend(queue, payload);
        Object received = rabbitTemplate.receiveAndConvert(queue, 5_000);
        assertThat(received).isEqualTo(payload);
    }
}
