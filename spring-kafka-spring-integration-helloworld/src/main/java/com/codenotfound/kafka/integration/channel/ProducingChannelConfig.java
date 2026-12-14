package com.codenotfound.kafka.integration.channel;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.integration.channel.DirectChannel;
import org.springframework.integration.dsl.IntegrationFlow;
import org.springframework.integration.kafka.dsl.Kafka;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.messaging.MessageChannel;

@Configuration
public class ProducingChannelConfig {

  @Bean
  public MessageChannel producingChannel() {
    return new DirectChannel();
  }

  @Bean
  public IntegrationFlow producingFlow(KafkaTemplate<String, String> kafkaTemplate,
      @Value("${app.topic.spring-integration}") String topic) {
    return IntegrationFlow.from(producingChannel())
        .handle(Kafka.outboundChannelAdapter(kafkaTemplate).topic(topic)
            .messageKey("kafka-integration"))
        .get();
  }
}
