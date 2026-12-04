package com.finsight.validation;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.amqp.core.Queue;
import org.springframework.context.annotation.Bean;

@SpringBootApplication
public class CompatibilitySpikeApplication {

    public static void main(String[] args) {
        SpringApplication.run(CompatibilitySpikeApplication.class, args);
    }

    @Bean
    Queue compatibilityProbeQueue() {
        return new Queue("finsight.compatibility.probe", true);
    }
}
