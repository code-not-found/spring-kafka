package com.codenotfound.kafka;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.support.converter.RecordMessageConverter;
import org.springframework.kafka.support.converter.StringJacksonJsonMessageConverter;

@Configuration
public class JsonMessageConverterConfig {

  // Spring Boot adds this converter to the auto-configured KafkaTemplate
  // and to the auto-configured listener container factory
  @Bean
  public RecordMessageConverter jsonMessageConverter() {
    return new StringJacksonJsonMessageConverter();
  }
}
