package com.finsight.validation;

import static org.assertj.core.api.Assertions.assertThat;

import java.sql.DriverManager;
import org.junit.jupiter.api.Test;
import org.testcontainers.postgresql.PostgreSQLContainer;

class TestcontainersPostgresCompatibilityTest {

    @Test
    void testcontainersTwoStartsPostgresqlAndExecutesSql() throws Exception {
        try (PostgreSQLContainer postgres = new PostgreSQLContainer("postgres:17.12")) {
            postgres.withDatabaseName("finsight_test")
                    .withUsername("finsight")
                    .withPassword("test-only-password");
            postgres.start();

            try (var connection = DriverManager.getConnection(
                    postgres.getJdbcUrl(), postgres.getUsername(), postgres.getPassword());
                 var statement = connection.createStatement();
                 var result = statement.executeQuery("SELECT current_setting('server_version_num')")) {
                assertThat(result.next()).isTrue();
                assertThat(Integer.parseInt(result.getString(1))).isGreaterThan(0);
            }
        }
    }
}
