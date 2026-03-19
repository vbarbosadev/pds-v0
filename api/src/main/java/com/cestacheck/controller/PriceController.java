package com.cestacheck.controller;

import com.cestacheck.dto.PriceCheckRequest;
import com.cestacheck.dto.PriceCheckResponse;
import com.cestacheck.service.PriceAnalysisService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/prices")
public class PriceController {

    private final PriceAnalysisService service;

    public PriceController(PriceAnalysisService service) {
        this.service = service;
    }

    @PostMapping("/check")
    public ResponseEntity<PriceCheckResponse> check(@Valid @RequestBody PriceCheckRequest req) {
        return ResponseEntity.ok(service.analyze(req));
    }

    @GetMapping("/products")
    public ResponseEntity<List<Map<String, Object>>> products() {
        return ResponseEntity.ok(service.listProducts());
    }
}
